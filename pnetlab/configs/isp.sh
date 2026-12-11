#!/bin/sh
# ISP (Internet simulada) - eth1 = WAN (10.0.0.1)
ip addr add 10.0.0.1/24 dev eth1
ip link set eth1 up
mkdir -p /var/www && echo "<h1>Internet (ISP) 10.0.0.1</h1>" > /var/www/index.html
cd /var/www && python3 -m http.server 80 >/dev/null 2>&1 &
echo "ISP pronto."
