#!/bin/bash
set -e
sysctl -w net.ipv4.ip_forward=1 >/dev/null
ip route add default via 10.0.0.1 dev eth0 2>/dev/null || true
nft flush ruleset
nft -f - <<'NFT'
table inet fafefifor {
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related accept
    # convidado (eth6): somente Internet
    iifname "eth6" oifname "eth0" accept
    # alunos (eth3): Internet + servidores (web/dns)
    iifname "eth3" oifname "eth0" accept
    iifname "eth3" ip daddr 10.10.40.0/24 tcp dport {80,443} accept
    iifname "eth3" ip daddr 10.10.40.0/24 udp dport 53 accept
    # docentes (eth2): Internet + servidores + voip
    iifname "eth2" oifname "eth0" accept
    iifname "eth2" ip daddr 10.10.40.0/24 tcp dport {80,443} accept
    iifname "eth2" ip daddr 10.10.50.0/24 accept
    # admin (eth1): Internet + servidores + voip
    iifname "eth1" oifname "eth0" accept
    iifname "eth1" ip daddr 10.10.40.0/24 accept
    iifname "eth1" ip daddr 10.10.50.0/24 accept
    # voip (eth5): Internet
    iifname "eth5" oifname "eth0" accept
  }
  chain postrouting {
    type nat hook postrouting priority 100; policy accept;
    ip saddr 10.10.0.0/16 oifname "eth0" masquerade
  }
}
NFT
echo "FW configurado."
