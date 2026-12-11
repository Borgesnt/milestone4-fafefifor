# Appliances e equivalência (Milestone 3 ↔ PNETLab)

| Elemento M3 | Elemento PNETLab | Equivalência | Limitação |
|---|---|---|---|
| FortiGate 70G (HA) | 2× Linux (Ubuntu) + nftables + keepalived | Roteamento, NAT, filtragem por VLAN, políticas | Não reproduz IPS/antimalware reais, throughput de hardware, HA do ASIC |
| Ubiquiti UniFi Pro Max 48 (core/ acesso) | Open vSwitch (Switch) | VLAN 802.1Q, trunk, L2 | Sem PoE, sem controladora UniFi, sem capacidade real de portas |
| Ubiquiti UniFi U6+ (AP) | Não emulado (ou SSID no host) | — | Wi-Fi/802.1X/rádio NÃO são representáveis no PNETLab (físico) |
| Dell PowerEdge T360 (cluster) | 2× Linux (Ubuntu) | Serviços (DHCP/DNS, Moodle, FreePBX, NetBox) | Sem cluster Proxmox real, sem HA de VM |
| Synology DS923+ (NAS) | Linux com diretório NFS/SMB | Compartilhamento de arquivos | Sem snapshots/SHR-2 reais |
| Kea DHCP + BIND 9 | dnsmasq | DHCP por VLAN + DNS interno | Recursos avançados (HA Kea, DNSSEC) |
| FreePBX (Asterisk) | Linux (SIP simulated) | Presença do serviço na VLAN 50 | Sem mídia RTP real / codecs |
| Telefone IP Yealink T33G | VPC/Linux na VLAN 50 | Endpoint VoIP | Sem PoE, sem handset |

# Imagens necessárias no PNETLab

| Imagem | Qtd. | Uso |
|---|---|---|
| Ubuntu/Debian (Linux) | 6–8 | FW-A, FW-B, ISP1/ISP2, SRV-* |
| Open vSwitch (Switch) | 6 | core-1, core-2, acc-T, acc-P1, acc-P2 (+1) |
| VPC (Virtual PC) | 4–6 | clientes de teste (aluno, admin, convidado, docente, voz) |
