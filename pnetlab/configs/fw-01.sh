#!/bin/sh
# FW-01 (firewall HA ativo - MATRIZ) - dual-stack IPv4/IPv6 + VPN IPsec filial
# eth1=WAN(10.0.0.2)  eth2=trunk 802.1Q (subinterfaces = 9 VLANs)
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq nftables strongswan >/dev/null 2>&1
sysctl -w net.ipv4.ip_forward=1 >/dev/null
sysctl -w net.ipv6.conf.all.forwarding=1 >/dev/null

ip addr add 10.0.0.2/24 dev eth1
ip link set eth1 up
ip link set eth2 up

# Subinterfaces 802.1Q: VLAN -> (IPv4, IPv6)
add_vlan() {
  local v=$1 ip4=$2 ip6=$3
  ip link add link eth2 name eth2.$v type vlan id $v
  ip link set eth2.$v up
  ip addr add $ip4 dev eth2.$v
  ip -6 addr add $ip6 dev eth2.$v
}
add_vlan 10 "10.10.10.1/24" "2001:db8:10:a::1/64"
add_vlan 20 "10.10.20.1/24" "2001:db8:10:14::1/64"
add_vlan 30 "10.10.30.1/24" "2001:db8:10:1e::1/64"
add_vlan 40 "10.10.40.1/24" "2001:db8:10:28::1/64"
add_vlan 50 "10.10.50.1/24" "2001:db8:10:32::1/64"
add_vlan 60 "10.10.60.1/24" "2001:db8:10:3c::1/64"
add_vlan 70 "10.10.70.1/24" "2001:db8:10:46::1/64"
add_vlan 80 "10.10.80.1/24" "2001:db8:10:50::1/64"
add_vlan 90 "10.10.90.1/24" "2001:db8:10:5a::1/64"

ip route add default via 10.0.0.1 dev eth1

# VPN IPsec site-to-site com a filial
cat > /etc/ipsec.conf <<'C'
config setup
conn matriz-filial
    keyexchange=ikev2
    authby=secret
    auto=start
    left=10.0.0.2
    leftsubnet=10.10.0.0/16
    right=10.0.0.3
    rightsubnet=10.20.0.0/16
    ike=aes256-sha256-modp2048
    esp=aes256-sha256
C
echo '10.0.0.2 10.0.0.3 : PSK "fafefifor2026"' > /etc/ipsec.secrets
ipsec restart 2>/dev/null || ipsec start

nft flush ruleset
nft -f - <<'NFT'
table inet fafefifor {
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related accept
    # filial (via VPN, entra na WAN) -> servidores
    iifname "eth1" ip saddr 10.20.0.0/16 ip daddr 10.10.40.0/24 accept
    # convidados (70) e wifi (60)
    iifname "eth2.70" oifname "eth1" accept
    iifname "eth2.60" oifname "eth1" accept
    iifname "eth2.60" ip daddr 10.10.40.0/24 tcp dport {80,443} accept
    iifname "eth2.60" ip daddr 10.10.40.0/24 udp dport 53 accept
    # alunos (30)
    iifname "eth2.30" oifname "eth1" accept
    iifname "eth2.30" ip daddr 10.10.40.0/24 tcp dport {80,443} accept
    iifname "eth2.30" ip daddr 10.10.40.0/24 udp dport 53 accept
    # docentes (20)
    iifname "eth2.20" oifname "eth1" accept
    iifname "eth2.20" ip daddr 10.10.40.0/24 tcp dport {80,443} accept
    iifname "eth2.20" ip daddr 10.10.50.0/24 accept
    # admin (10): tudo + filial
    iifname "eth2.10" oifname "eth1" accept
    iifname "eth2.10" ip daddr 10.10.0.0/16 accept
    # voip (50)
    iifname "eth2.50" oifname "eth1" accept
  }
  chain postrouting {
    type nat hook postrouting priority 100; policy accept;
    ip saddr 10.10.0.0/16 oifname "eth1" masquerade
  }
}
NFT
bash snmp-common.sh
echo "FW-01 MATRIZ configurado (VLANs + NAT + firewall + VPN)."
