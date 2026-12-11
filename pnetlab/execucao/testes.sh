#!/bin/bash
R=/tmp/opencode/lab/resultados.txt
: > $R
run() { echo "===== $1 =====" | tee -a $R; shift; "$@" 2>&1 | tee -a $R; echo | tee -a $R; }

run "T-01 (RT-03): ALUNO(10.10.30.50) -> ADMIN(10.10.10.50) [esperado: BLOQUEADO]" \
  docker exec aluno ping -c 2 -W 2 10.10.10.50

run "T-02 (RT-03/06): CONVIDADO(10.10.70.50) -> SERVIDOR(10.10.40.10) [esperado: BLOQUEADO]" \
  docker exec convidado ping -c 2 -W 2 10.10.40.10

run "T-10 (RT-03): ALUNO -> DOCENTE(10.10.20.50) [esperado: BLOQUEADO]" \
  docker exec aluno ping -c 2 -W 2 10.10.20.50

run "T-03 (RT-01): ALUNO -> INTERNET (http://10.0.0.1) [esperado: OK via NAT]" \
  docker exec aluno sh -c "wget -qO- --timeout=3 http://10.0.0.1/ 2>&1 | head -2"

run "T-04 (RT-06): CONVIDADO -> INTERNET [esperado: OK]" \
  docker exec convidado sh -c "wget -qO- --timeout=3 http://10.0.0.1/ 2>&1 | head -2"

run "T-07 (RT-04): ALUNO -> MOODLE (http://10.10.40.10) [esperado: OK]" \
  docker exec aluno sh -c "wget -qO- --timeout=3 http://10.10.40.10/ 2>&1 | head -2"

run "T-12 (RT-03): ADMIN(10.10.10.50) -> SERVIDOR(10.10.40.10) [esperado: OK]" \
  docker exec admin ping -c 2 -W 2 10.10.40.10

run "T-09 (RT-07): VOZ(10.10.50.50) -> INTERNET [esperado: OK]" \
  docker exec voz sh -c "wget -qO- --timeout=3 http://10.0.0.1/ 2>&1 | head -2"

run "T-05 (RT-10): DHCPCLI obtem IP via dnsmasq (VLAN 40) [esperado: lease de 10.10.40.100-150]" \
  docker exec dhcpcli sh -c "ip addr flush dev eth0 2>/dev/null; udhcpc -i eth0 -n -q 2>&1; echo '--- IP obtido:'; ip -4 addr show eth0 | grep inet"

run "T-06 (RT-11): DNS - ALUNO resolve moodle.fafefifor.edu.br [esperado: 10.10.40.10]" \
  docker exec aluno sh -c "dig moodle.fafefifor.edu.br @10.10.40.10 +short 2>&1"

run "EVIDENCIA: nftables do firewall (deny-by-default)" \
  docker exec fw nft list ruleset 2>&1 | head -30

echo "==> RESULTADOS: $R"
