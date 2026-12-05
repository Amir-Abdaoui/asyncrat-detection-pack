#!/usr/bin/env bash
set -euo pipefail

# Install the network sensor packages on Kali.
# Review before running. This script changes the Kali VM only.

sudo apt update
sudo apt install -y inetsim suricata tcpdump

# Optional: Zeek may be available as "zeek" or "bro" depending on the Kali release.
if apt-cache show zeek >/dev/null 2>&1; then
  sudo apt install -y zeek
else
  echo "Zeek package not found; skipping optional install."
fi

echo
echo "Next steps:"
echo "1. Add a VMnet2 NIC to the Kali VM."
echo "2. Assign 10.10.10.10/24 to that interface."
echo "3. Edit /etc/inetsim/inetsim.conf and set service_bind_address 10.10.10.10."
echo "4. Start INetSim: sudo inetsim"
echo "5. Start capture: sudo tcpdump -i <vmnet2-iface> -w /cases/asyncrat/capture.pcap"
