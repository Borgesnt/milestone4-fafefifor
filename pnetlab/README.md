# Reprodução do laboratório no PNETLab

## 1. Preparar
1. No PNETLab, crie um **Lab** novo ("FAFEFIFOR-M4").
2. Baixe as imagens: **Linux (Ubuntu/Debian)** e use os nós **Switch** (Open vSwitch) e **VPC**.
3. Adicione os nós conforme `topologia.txt`.

## 2. Topologia (ligações)
- ISP1 ↔ FW-A eth0 ; ISP2 ↔ FW-B eth0
- FW-A eth1 ↔ core-1 ; FW-B eth1 ↔ core-2
- core-1/core-2 ↔ acc-T, acc-P1, acc-P2 (uplinks)
- clientes ligados aos access switches; servidores ligados ao core.

## 3. Configurar (colar via console)
- **FW-A**: `bash configs/fw-a.sh` (VLANs, gateways, NAT, nftables).
- **SRV-DHCP-DNS**: `bash configs/srv-dhcp-dns.sh` (DHCP por VLAN + DNS).
- **SRV-MOODLE**: IP 10.10.40.20 (serviço HTTP na porta 80).
- **SRV-FREEPBX**: IP 10.10.50.10 (simula PABX na VLAN 50).
- **VLANs nos switches**: criar as VLANs 10/20/30/40/50/60/70/80/90 e os trunks.

## 4. Rodar os testes
Execute `planodetestes` (seção 6 do documento) na ordem T-01 a T-12,
capturando a saída (ping/traceroute/nmap/dig) como evidência.

## 5. Notas
- HA (keepalived) é opcional no lab; documente como limitação.
- Não alegar validação de desempenho físico: o PNETLab valida topologia,
  endereçamento, VLANs e políticas, não throughput/rádio/PoE.
