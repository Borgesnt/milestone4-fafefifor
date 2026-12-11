# SNMPv3 (authPriv) para monitoramento via Zabbix proxy
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq snmpd >/dev/null 2>&1
cat > /etc/snmp/snmpd.conf <<'C'
agentAddress udp:161
createUser zabbix-mon SHA-256 "Faf3fif0r@uth" AES "Faf3fif0r@Pr1v"
rouser zabbix-mon authPriv
sysLocation FAFEFIFOR
sysContact TI
C
service snmpd restart 2>/dev/null || (snmpd &)
echo "SNMPv3 ativo."
