from __future__ import annotations

import socket
import struct
import threading
import time

from tools.lab_sensor import build_dns_response, parse_dns_query, parse_tls_sni


def dns_query(name: str, qtype: int = 1, transaction_id: int = 0x1234) -> bytes:
    qname = b"".join(bytes([len(label)]) + label.encode() for label in name.split(".")) + b"\x00"
    header = struct.pack("!HHHHHH", transaction_id, 0x0100, 1, 0, 0, 0)
    return header + qname + struct.pack("!HH", qtype, 1)


def tls_client_hello(sni: str) -> bytes:
    server_name = sni.encode()
    entry = b"\x00" + struct.pack("!H", len(server_name)) + server_name
    extension = struct.pack("!H", len(entry)) + entry
    sni_extension = struct.pack("!HH", 0, len(extension)) + extension

    hello = (
        b"\x03\x03"                    # TLS 1.2
        + b"\x00" * 32                  # random
        + b"\x00"                       # session id length
        + b"\x00\x02\x13\x01"           # cipher suites
        + b"\x01\x00"                   # compression methods
        + struct.pack("!H", len(sni_extension)) + sni_extension
    )
    handshake = b"\x01" + len(hello).to_bytes(3, "big") + hello
    return b"\x16\x03\x01" + len(handshake).to_bytes(2, "big") + handshake


def test_parse_dns_query_roundtrip() -> None:
    parsed = parse_dns_query(dns_query("c2.example.com"))

    assert parsed is not None
    transaction_id, qname, qtype, _end = parsed
    assert transaction_id == 0x1234
    assert qname == "c2.example.com"
    assert qtype == 1


def test_dns_response_answers_with_sensor_ip() -> None:
    response = build_dns_response(dns_query("c2.example.com"), "192.168.201.1")

    assert response[:2] == b"\x12\x34"
    assert struct.unpack("!H", response[6:8])[0] == 1  # one answer
    assert response.endswith(socket.inet_aton("192.168.201.1"))


def test_dns_response_to_non_a_query_has_no_answers() -> None:
    response = build_dns_response(dns_query("c2.example.com", qtype=28), "192.168.201.1")

    assert struct.unpack("!H", response[6:8])[0] == 0


def test_parse_tls_sni() -> None:
    assert parse_tls_sni(tls_client_hello("update.example.net")) == "update.example.net"


def test_parse_tls_sni_rejects_plain_http() -> None:
    assert parse_tls_sni(b"GET / HTTP/1.1\r\n\r\n") is None


def test_tcp_listener_logs_connection(tmp_path) -> None:
    from tools.lab_sensor import EventLog, TCPHandler, TCPListener

    log = EventLog(tmp_path / "events.jsonl")
    server = TCPListener(("127.0.0.1", 0), TCPHandler)
    server.log = log
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        with socket.create_connection(server.server_address, timeout=5) as client:
            client.sendall(b"\x00\x00\x00\x0aHELLO")
    finally:
        time.sleep(0.3)
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        for handler_thread in list(getattr(server, "_threads", []) or []):
            handler_thread.join(timeout=5)

    line = (tmp_path / "events.jsonl").read_text(encoding="utf-8").strip()
    assert '"event": "tcp"' in line
    assert '"length_prefix_be": 10' in line
    assert '"port":' in line
