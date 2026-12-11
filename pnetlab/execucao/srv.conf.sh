#!/bin/sh
ip route add default via 10.10.40.1 dev eth0 2>/dev/null || true
mkdir -p /var/www
echo "<h1>Moodle FAFEFIFOR (simulado) - 10.10.40.10</h1>" > /var/www/index.html
cat > /etc/dnsmasq.conf <<'C'
interface=eth0
bind-interfaces
domain=fafefifor.edu.br
local=/fafefifor.edu.br/
address=/moodle.fafefifor.edu.br/10.10.40.10
address=/www.fafefifor.edu.br/10.10.40.10
dhcp-range=10.10.40.100,10.10.40.150,24h
dhcp-option=option:router,10.10.40.1
dhcp-option=option:dns-server,10.10.40.10
C
dnsmasq -C /etc/dnsmasq.conf &
cd /var/www && python3 -m http.server 80 >/dev/null 2>&1 &
echo "SRV pronto (dnsmasq + http)."
