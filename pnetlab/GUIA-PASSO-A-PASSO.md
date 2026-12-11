# GUIA COMPLETO — Reproduzir o laboratório no PNETLab (passo a passo)

Este guia reproduz no PNETLab exatamente o cenário FAFEFIFOR já validado na emulação
(ver pnetlab/execucao/resultados.txt). O objetivo é gerar os mesmos resultados + capturas.

---

## PARTE 0 — Instalar o PNETLab (uma vez)

1. Baixar o PNETLab (grátis) em https://www.pnetlab.com/pages/download
   (escolher a versão VMware ou VirtualBox, conforme o que você tem).
2. Importar o arquivo .ova no VMware Workstation / VirtualBox.
3. Configurar a VM: RAM >= 8 GB (ideal 16 GB), CPU >= 2, e HABILITAR virtualização aninhada
   (VT-x/AMD-V) nas configurações do hipervisor.
4. Ligar a VM. No console, anotar o IP que aparece (ex.: 192.168.x.x).
5. Abrir no navegador: http://IP-DO-PNETLAB  (usuário/senha padrão mostrados na tela;
   normalmente admin/pnetlab ou root/pnetlab — veja a doc).

## PARTE 1 — Baixar as imagens (appliances)

No menu da esquerda, em "Devices" / "Templates" (ou no Device Store), baixe:
- **Linux** (Debian ou Ubuntu) — será o firewall e o servidor.
- **Switch** e **VPC** — já vêm embutidos no PNETLab (não precisa baixar).

OBS: se você tiver a imagem FortiGate-VM, pode usar no lugar do Linux como firewall;
a política nftables abaixo é a tradução da política do FortiGate.

## PARTE 2 — Criar o Lab e adicionar os nós

1. "Add New Lab" → nome "FAFEFIFOR-M4".
2. Adicione os nós (arraste para a área de trabalho):
   | Nó | Template | Papel |
   |---|---|---|
   | ISP1 | Linux | Internet simulada (gateway 10.0.0.1) |
   | FW-A | Linux | Firewall (roteador/nftables) |
   | SRV | Linux | Servidor DHCP/DNS/Moodle (10.10.40.10) |
   | ADMIN | VPC | cliente VLAN 10 |
   | DOCENTE | VPC | cliente VLAN 20 |
   | ALUNO | VPC | cliente VLAN 30 |
   | VOZ | VPC | cliente VLAN 50 |
   | CONVIDADO | VPC | cliente VLAN 70 |
   | CORE | Switch | concentra o trunk do FW |
   | ACC-T/ACC-P1/ACC-P2 | Switch | switches de acesso |

3. Ligue (conecte) os cabos:
   - ISP1 eth0 <-> FW-A eth0
   - FW-A eth1 <-> CORE eth0
   - CORE eth1 <-> ACC-T ; CORE eth2 <-> ACC-P1 ; CORE eth3 <-> ACC-P2
   - ACC-T  <-> ADMIN, DOCENTE
   - ACC-P1 <-> ALUNO
   - ACC-P2 <-> CONVIDADO, VOZ
   - SRV    <-> CORE eth4

   (No PNETLab, configure a porta do CORE ligada ao FW como "trunk" com as VLANs 10,20,30,40,50,70.
    As portas dos switches de acesso para cada cliente ficam na respectiva VLAN:
    ADMIN->10, DOCENTE->20, ALUNO->30, SRV->40, VOZ->50, CONVIDADO->70.)

## PARTE 3 — Configurar o firewall (FW-A)

Abra o console do FW-A e cole (adaptado para trunk 802.1Q, exatamente como o M3 §3.5):
(está em pnetlab/configs/fw-a.sh — cole o conteúdo)
Resumo do que faz:
- cria subinterfaces eth1.10, .20, .30, .40, .50, .70 (802.1Q) com os gateways .1
- rota default via 10.0.0.1
- nftables com deny-by-default entre VLANs + NAT de saída (masquerade)

## PARTE 4 — Configurar o servidor (SRV)

Cole pnetlab/configs/srv-dhcp-dns.sh: dnsmasq (DHCP na VLAN 40 + DNS moodle->10.10.40.10)
e um servidor web na porta 80 (Moodle simulado).

## PARTE 5 — Configurar os clientes (VPC)

No console de cada VPC, atribuir IP estático:
- ADMIN:     ip 10.10.10.50/24 10.10.10.1
- DOCENTE:   ip 10.10.20.50/24 10.10.20.1
- ALUNO:     ip 10.10.30.50/24 10.10.30.1
- VOZ:       ip 10.10.50.50/24 10.10.50.1
- CONVIDADO: ip 10.10.70.50/24 10.10.70.1

## PARTE 6 — Rodar os testes (e capturar)

Execute e tire PRINT de cada um (são os mesmos T-01..T-12 do documento):

| # | Comando | Esperado |
|---|---|---|
| T-01 | no ALUNO: `ping 10.10.10.50` | bloqueado (timeout) |
| T-02 | no CONVIDADO: `ping 10.10.40.10` | bloqueado |
| T-03 | no ALUNO: `curl http://10.0.0.1` | página do ISP (NAT ok) |
| T-04 | no CONVIDADO: `curl http://10.0.0.1` | página do ISP |
| T-05 | cliente DHCP na VLAN 40 | recebe IP 10.10.40.x |
| T-06 | no ALUNO: `dig moodle.fafefifor.edu.br @10.10.40.10` | 10.10.40.10 |
| T-07 | no ALUNO: `curl http://10.10.40.10` | página do Moodle |
| T-12 | no ADMIN: `ping 10.10.40.10` | responde (0% loss) |
| T-09 | no VOZ: `curl http://10.0.0.1` | página do ISP |
| T-10 | no ALUNO: `ping 10.10.20.50` | bloqueado |

## PARTE 7 — Evidências (o que capturar)

1. Print da topologia montada (tela do lab com os nós e cabos).
2. Print do `nft list ruleset` no FW (prova o deny-by-default).
3. Print de cada teste acima (aprovado/bloqueado).
4. Print do DHCP entregando lease e do DNS resolvendo.

## NOTAS
- Os resultados DEVEM ser os mesmos de pnetlab/execucao/resultados.txt
  (que foi a validação funcional equivalente já executada).
- Wi-Fi, 802.1X, PoE, HA de hardware e throughput NÃO são validáveis no PNETLab —
  registrar como "não validado" no documento.
