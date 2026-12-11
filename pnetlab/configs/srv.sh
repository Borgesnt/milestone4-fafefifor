#!/bin/sh
# SRV (servidor DHCP/DNS/Moodle) - VLAN 40, dual-stack
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq dnsmasq >/dev/null 2>&1
ip addr add 10.10.40.10/24 dev eth1
ip -6 addr add 2001:db8:10:28::10/64 dev eth1
ip link set eth1 up
ip route add default via 10.10.40.1 dev eth1
mkdir -p /var/www && echo "<h1>Moodle FAFEFIFOR (10.10.40.10)</h1>" > /var/www/index.html
cat > /etc/dnsmasq.conf <<'C'
interface=eth1
bind-interfaces
domain=fafefifor.edu.br
local=/fafefifor.edu.br/
address=/moodle.fafefifor.edu.br/10.10.40.10
dhcp-range=10.10.40.100,10.10.40.150,24h
dhcp-option=option:router,10.10.40.1
dhcp-option=option:dns-server,10.10.40.10
C
dnsmasq -C /etc/dnsmasq.conf &
cd /var/www && python3 -m http.server 80 >/dev/null 2>&1 &
bash agent-common.sh
echo "SRV pronto (DNS + DHCP + Moodle, IPv4/IPv6)."
