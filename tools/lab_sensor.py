#!/usr/bin/env python3
"""Host-side sensor for the isolated AsyncRAT lab segment.

The analysis VM is attached to a host-only VMware network (VMnet1,
192.168.201.0/24). This tool lives on the host at 192.168.201.1 and plays the
part of the internet:

* a DNS server on UDP/53 that logs every query and answers A records with the
  sensor's own address, so the sample "resolves" its C2 and talks to us;
* TCP listeners on the ports AsyncRAT and droppers commonly use, which log the
  first bytes of each connection and, for HTTP, return a small page;
* TLS ClientHello parsing, so the SNI of any HTTPS beacon is recorded even
  though no certificate is presented.

Every event is appended to a JSONL file so it can be sanitised and attached to
the analysis report. Nothing is downloaded or executed: the sensor only reads
the first chunk of each connection.

Usage:
    python tools/lab_sensor.py --log out/lab-sensor.jsonl

Run it on the host while the sample detonates inside the guest.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import socket
import socketserver
import struct
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

MAX_READ = 64 * 1024
IDLE_TIMEOUT = 6.0

DEFAULT_PORTS = (6606, 6607, 80, 8080, 8000, 443, 4444, 5552, 1177)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class EventLog:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = threading.Lock()
        path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, event: dict) -> None:
        event.setdefault("ts", utc_now())
        line = json.dumps(event, sort_keys=True)
        with self.lock:
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")
        print(line, flush=True)


def parse_dns_query(packet: bytes) -> tuple[int, str, int, int] | None:
    """Return (transaction_id, qname, qtype, question_end) or None."""
    if len(packet) < 12:
        return None
    transaction_id, _flags, qdcount = struct.unpack("!HHH", packet[:6])
    if qdcount < 1:
        return None

    labels = []
    offset = 12
    while offset < len(packet):
        length = packet[offset]
        offset += 1
        if length == 0:
            break
        if length & 0xC0:
            return None
        if offset + length > len(packet):
            return None
        labels.append(packet[offset:offset + length].decode("latin-1"))
        offset += length

    if offset + 4 > len(packet):
        return None
    qtype, _qclass = struct.unpack("!HH", packet[offset:offset + 4])
    return transaction_id, ".".join(labels), qtype, offset + 4


def build_dns_response(packet: bytes, answer_ip: str) -> bytes:
    """Answer an A query with answer_ip; answer other types with NOERROR/0."""
    parsed = parse_dns_query(packet)
    if parsed is None:
        return b""
    transaction_id, _qname, qtype, question_end = parsed
    question = packet[12:question_end]

    flags = 0x8180  # standard response, recursion available, no error
    if qtype != 1:
        header = struct.pack("!HHHHHH", transaction_id, flags, 1, 0, 0, 0)
        return header + question

    header = struct.pack("!HHHHHH", transaction_id, flags, 1, 1, 0, 0)
    answer = (
        b"\xc0\x0c"                       # pointer to the question name
        + struct.pack("!HHIH", 1, 1, 30, 4)  # type A, class IN, ttl 30, 4 bytes
        + socket.inet_aton(answer_ip)
    )
    return header + question + answer


def parse_tls_sni(payload: bytes) -> str | None:
    """Extract the server name from a TLS ClientHello, or None."""
    if len(payload) < 5 or payload[0] != 0x16:
        return None
    record_length = int.from_bytes(payload[3:5], "big")
    body = payload[5:5 + record_length]
    if len(body) < 4 or body[0] != 0x01:
        return None

    handshake_length = int.from_bytes(body[1:4], "big")
    hello = body[4:4 + handshake_length]
    if len(hello) < 34:
        return None

    offset = 34  # version + random
    session_id_length = hello[offset]
    offset += 1 + session_id_length
    if offset + 2 > len(hello):
        return None
    cipher_length = int.from_bytes(hello[offset:offset + 2], "big")
    offset += 2 + cipher_length
    if offset >= len(hello):
        return None
    compression_length = hello[offset]
    offset += 1 + compression_length
    if offset + 2 > len(hello):
        return None
    extensions_length = int.from_bytes(hello[offset:offset + 2], "big")
    offset += 2
    end = min(offset + extensions_length, len(hello))

    while offset + 4 <= end:
        ext_type = int.from_bytes(hello[offset:offset + 2], "big")
        ext_length = int.from_bytes(hello[offset + 2:offset + 4], "big")
        offset += 4
        extension = hello[offset:offset + ext_length]
        offset += ext_length
        if ext_type == 0 and len(extension) > 5:
            # server_name list: type(1) length(2) name_type(1) name_len(2) name
            name_length = int.from_bytes(extension[3:5], "big")
            return extension[5:5 + name_length].decode("latin-1", "replace")
    return None


class DNSServer(socketserver.BaseRequestHandler):
    def handle(self) -> None:
        data, sock = self.request
        parsed = parse_dns_query(data)
        if parsed is None:
            return
        _transaction_id, qname, qtype, _end = parsed
        self.server.log.write({
            "event": "dns",
            "peer": f"{self.client_address[0]}:{self.client_address[1]}",
            "qname": qname,
            "qtype": qtype,
        })
        response = build_dns_response(data, self.server.answer_ip)
        if response:
            sock.sendto(response, self.client_address)


class DNSUDP(socketserver.ThreadingUDPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, handler, log, answer_ip):
        self.log = log
        self.answer_ip = answer_ip
        super().__init__(address, handler)


class TCPHandler(socketserver.BaseRequestHandler):
    def handle(self) -> None:
        sock: socket.socket = self.request
        sock.settimeout(IDLE_TIMEOUT)
        port = self.server.server_address[1]
        peer = f"{self.client_address[0]}:{self.client_address[1]}"
        chunks = []
        total = 0
        try:
            while total < MAX_READ:
                block = sock.recv(min(4096, MAX_READ - total))
                if not block:
                    break
                chunks.append(block)
                total += len(block)
                # A single request is enough for HTTP; AsyncRAT sends one packet.
                if b"\r\n\r\n" in b"".join(chunks) or len(chunks) > 8:
                    break
        except socket.timeout:
            pass
        except OSError:
            pass

        payload = b"".join(chunks)
        event = {
            "event": "tcp",
            "peer": peer,
            "port": port,
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest() if payload else None,
            "head_hex": payload[:512].hex(),
            "head_ascii": "".join(chr(b) if 32 <= b < 127 else "." for b in payload[:512]),
        }
        if len(payload) >= 4:
            event["length_prefix_be"] = int.from_bytes(payload[:4], "big")
        sni = parse_tls_sni(payload)
        if sni:
            event["tls_sni"] = sni
        if port in (80, 8080, 8000) and payload.startswith((b"GET ", b"POST ", b"HEAD ")):
            event["http_request"] = payload.split(b"\r\n", 1)[0].decode("latin-1", "replace")
            body = b"<html><body>ok</body></html>"
            response = (
                b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n"
                + f"Content-Length: {len(body)}\r\n".encode()
                + b"Connection: close\r\n\r\n"
                + body
            )
            try:
                sock.sendall(response)
                event["response"] = "http-200"
            except OSError:
                pass
        self.server.log.write(event)


class TCPListener(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def bind_tcp(port: int, log: EventLog) -> socketserver.ThreadingTCPServer | None:
    try:
        server = TCPListener(("0.0.0.0", port), TCPHandler)
    except OSError as exc:
        print(f"warning: cannot listen on tcp/{port}: {exc}", file=sys.stderr)
        return None
    server.log = log
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fake C2 / DNS sensor for the analysis lab")
    parser.add_argument("--log", type=Path, default=Path("out/lab-sensor.jsonl"))
    parser.add_argument("--answer-ip", default="192.168.201.1")
    parser.add_argument("--dns-bind", default="0.0.0.0")
    parser.add_argument("--ports", type=int, nargs="*", default=list(DEFAULT_PORTS))
    parser.add_argument("--seconds", type=float, default=0, help="Stop after N seconds (0 = run until Ctrl+C)")
    args = parser.parse_args(argv)

    log = EventLog(args.log)
    log.write({"event": "start", "answer_ip": args.answer_ip, "ports": args.ports})

    dns = DNSUDP((args.dns_bind, 53), DNSServer, log, args.answer_ip)
    threading.Thread(target=dns.serve_forever, daemon=True).start()
    print(f"DNS listening on {args.dns_bind}:53 -> {args.answer_ip}", flush=True)

    listeners = [bind_tcp(port, log) for port in args.ports]
    active = [str(port) for port, server in zip(args.ports, listeners) if server]
    log.write({"event": "listening", "tcp_ports": active})
    print(f"TCP listening on: {', '.join(active)}", flush=True)

    started = time.monotonic()
    try:
        while True:
            time.sleep(0.5)
            if args.seconds and time.monotonic() - started >= args.seconds:
                break
    except KeyboardInterrupt:
        pass
    finally:
        log.write({"event": "stop"})
        dns.shutdown()
        for server in listeners:
            if server:
                server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
