# LAB COMPLETO FAFEFIFOR — Como configurar (após importar)

Topologia: 28 nós, dual-stack IPv4/IPv6, 9 VLANs, HA firewall, 2 core + 4 acesso,
2 servidores + NAS, 8 PCs de laboratório, filial com VPN IPsec.

## Mapa de configuração (qual script em qual nó)

| Nó | Script (colar no console) |
|---|---|
| FW-01 | `fw-01.sh` |
| FW-02 | (standby HA; mesma config do FW-01 quando ativo) |
| FW-FIL | `fw-fil.sh` |
| SW-CORE-01 | `switch-core01.sh` |
| SW-CORE-02 | `switch-core02.sh` |
| SW-T-01 | `switch-t01.sh` |
| SW-P1-01 | `switch-p1-01.sh` |
| SW-P1-02 | `switch-p1-02.sh` |
| SW-P2-01 | `switch-p2-01.sh` |
| SW-FIL | `switch-fil.sh` |
| SRV-01 / SRV-02 | `srv.sh` |
| ISP | `isp.sh` |
| ADMIN, DOCENTE, LAB-01..08, VOZ, GUEST, FIL-PC | comandos de `clientes.sh` |

## VLANs (IPv4 / IPv6)

| VLAN | Nome | IPv4 | IPv6 (doc) |
|---|---|---|---|
| 10 | ADMIN | 10.10.10.0/24 | 2001:db8:10:a::/64 |
| 20 | DOCENTES | 10.10.20.0/24 | 2001:db8:10:14::/64 |
| 30 | LAB-ALUNOS | 10.10.30.0/24 | 2001:db8:10:1e::/64 |
| 40 | SERVIDORES | 10.10.40.0/24 | 2001:db8:10:28::/64 |
| 50 | VOIP | 10.10.50.0/24 | 2001:db8:10:32::/64 |
| 60 | WIFI-INST | 10.10.60.0/24 | 2001:db8:10:3c::/64 |
| 70 | WIFI-GUEST | 10.10.70.0/24 | 2001:db8:10:46::/64 |
| 80 | MGMT | 10.10.80.0/24 | 2001:db8:10:50::/64 |
| 90 | DMZ | 10.10.90.0/24 | 2001:db8:10:5a::/64 |

Filial: 10.20.0.0/16 (LAN 10.20.10.0/24, 2001:db8:20:a::/64).

## Ordem de configuração
1. Ligar os switches primeiro e colar `switch-*.sh` (cria o br0 com trunk/access).
2. Ligar FW-01 e colar `fw-01.sh` (VLANs + NAT + VPN).
3. Ligar FW-FIL e colar `fw-fil.sh`.
4. Ligar SRV e colar `srv.sh`; ISP com `isp.sh`.
5. Ligar os clientes e colar os comandos de `clientes.sh`.

## Testes principais
- **IPv4**: LAB-01 `ping 10.10.40.10` (OK); LAB-01 `ping 10.10.10.50` (bloqueado).
- **IPv6**: LAB-01 `ping6 2001:db8:10:28::10` (OK); GUEST `ping6 2001:db8:10:28::10` (bloqueado).
- **VPN/filial**: FIL-PC `ping 10.10.40.10` (via túnel); ADMIN `ping 10.20.10.50`.
- **DHCP/DNS**: cliente DHCP na VLAN 40; `dig moodle.fafefifor.edu.br @10.10.40.10`.

## Observações
- FW-02 é standby do HA (ativo-passivo); emulação não reproduz failover de ASIC.
- 8 PCs representam os 80 (2 por laboratório) — 80 nós não é prático; inventário real no NetBox.
- Wi-Fi (rádio), PoE, throughput e HA de hardware ficam como "não validado" (limitação da emulação).
