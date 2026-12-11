# Zabbix agent2 (passivo) para servidores — o proxy coleta
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq zabbix-agent2 >/dev/null 2>&1 || {
  echo "zabbix-agent2 via apt falhou; tentando agente snmpd como fallback"
  bash snmp-common.sh
  exit 0
}
service zabbix-agent2 restart 2>/dev/null || zabbix_agent2 &
echo "Zabbix agent2 ativo (porta 10050)."
