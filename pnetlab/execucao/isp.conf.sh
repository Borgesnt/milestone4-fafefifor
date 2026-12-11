#!/bin/sh
mkdir -p /var/www
echo "<h1>Internet (ISP simulado) - 10.0.0.1</h1>" > /var/www/index.html
cd /var/www && python3 -m http.server 80 >/dev/null 2>&1 &
echo "ISP pronto (http)."
