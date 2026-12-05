# Kali sensor VM

## Network

Add a second NIC to the Kali VM and attach it to `VMnet2`. Keep the existing NAT adapter for updates, but disconnect NAT before detonation.

Example inside Kali:

```bash
ip -br addr
sudo ip addr add 10.10.10.10/24 dev eth1
sudo ip link set eth1 up
```

Do not enable IP forwarding. The Windows VM must not reach the internet through Kali.

## INetSim

Edit `/etc/inetsim/inetsim.conf`:

```text
service_bind_address 10.10.10.10
dns_default_ip 10.10.10.10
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

- Confirm the Windows VM resolves DNS to `10.10.10.10`.
- Snapshot the Kali VM before changing its network configuration.
- Keep the sensor isolated from any production network.
