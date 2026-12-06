# Kali sensor VM

Kali remains the documented location for a purpose-built network sensor
(INetSim, Suricata, Zeek, tcpdump). For the current run of the lab the sensor
host process (`tools/lab_sensor.py`) is run on the Windows 11 host against the
same host-only segment, which produces the same DNS/TCP/HTTP/SNI evidence
without booting a second VM.

## Network

Add a second NIC to the Kali VM and attach it to `VMnet1` (or `VMnet2`). Keep the
existing NAT adapter for updates, but disconnect NAT before detonation.

Example inside Kali:

```bash
ip -br addr
sudo ip addr add 192.168.201.10/24 dev eth1
sudo ip link set eth1 up
```

## INetSim

Edit `/etc/inetsim/inetsim.conf`:

```text
service_bind_address 192.168.201.1
dns_default_ip 192.168.201.1
```

Start:

```bash
sudo inetsim
```

## Packet capture

```bash
sudo mkdir -p /cases/asyncrat
sudo tcpdump -i eth1 -w /cases/asyncrat/capture.pcap
```

Do not publish unsanitized captures.

## Suricata

```bash
sudo suricata -i eth1
```

## Zeek

```bash
sudo zeek -i eth1
```

## Notes

- Confirm the Windows VM resolves DNS to the sensor.
- Snapshot the Kali VM before changing its network configuration.
- Keep the sensor isolated from any production network.

## Host-side sensor (used in this run)

```bash
python tools/lab_sensor.py --log out/lab-sensor.jsonl --ports 6606 80 8080 8000
```

- Listens on TCP and UDP.
- Answers DNS with the sensor address, logs queries.
- Returns `200 OK` on the common HTTP ports so download attempts can be studied.
- Extracts TLS SNI from ClientHello without terminating TLS.

Run it while the sample detonates in the Windows VM.
