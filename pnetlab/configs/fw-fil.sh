#!/bin/sh
# FW-FIL (firewall da FILIAL) - dual-stack + VPN IPsec de volta para a matriz
# eth1=WAN(10.0.0.3)  eth2=trunk para SW-FIL (LAN 10.20.10.0/24)
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq nftables strongswan >/dev/null 2>&1
sysctl -w net.ipv4.ip_forward=1 >/dev/null
sysctl -w net.ipv6.conf.all.forwarding=1 >/dev/null

ip addr add 10.0.0.3/24 dev eth1
ip link set eth1 up
ip link set eth2 up
ip link add link eth2 name eth2.10 type vlan id 10
ip link set eth2.10 up
ip addr add 10.20.10.1/24 dev eth2.10
ip -6 addr add 2001:db8:20:a::1/64 dev eth2.10
ip route add default via 10.0.0.1 dev eth1

cat > /etc/ipsec.conf <<'C'
config setup
conn matriz-filial
    keyexchange=ikev2
    authby=secret
    auto=start
    left=10.0.0.3
    leftsubnet=10.20.0.0/16
    right=10.0.0.2
    rightsubnet=10.10.0.0/16
    ike=aes256-sha256-modp2048
    esp=aes256-sha256
C
echo '10.0.0.3 10.0.0.2 : PSK "fafefifor2026"' > /etc/ipsec.secrets
ipsec restart 2>/dev/null || ipsec start

nft flush ruleset
nft -f - <<'NFT'
table inet fafefifor_filial {
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related accept
    iifname "eth2.10" oifname "eth1" accept
    iifname "eth2.10" ip daddr 10.10.0.0/16 accept
  }
  chain postrouting {
    type nat hook postrouting priority 100; policy accept;
    ip saddr 10.20.0.0/16 oifname "eth1" masquerade
  }
}
NFT
echo "FW-FIL configurado (LAN filial IPv4/IPv6 + NAT + VPN para matriz)."
