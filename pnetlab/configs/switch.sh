#!/bin/sh
# Switch L2 (Open vSwitch) generico. Uso:
#   bash switch.sh "trunk=eth1,eth2" "access=eth3:10" "access=eth4:20"
# trunk=if -> porta trunk (todas as VLANs). access=if:vlan -> porta de acesso.
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq openvswitch-switch >/dev/null 2>&1
TRUNKS="10,20,30,40,50,60,70,80,90"
ovs-vsctl --if-exists del-br br0
ovs-vsctl add-br br0
for spec in "$@"; do
  kind=${spec%%=*}; val=${spec#*=}
  case "$kind" in
    trunk) for iface in $(echo "$val" | tr ',' ' '); do
             ovs-vsctl add-port br0 "$iface"
             ovs-vsctl set port "$iface" trunks="$TRUNKS"
           done ;;
    access) iface=${val%%:*}; vlan=${val##*:}
             ovs-vsctl add-port br0 "$iface" tag="$vlan" ;;
  esac
done
bash snmp-common.sh
echo "Switch configurado: br0 com" "$@"
