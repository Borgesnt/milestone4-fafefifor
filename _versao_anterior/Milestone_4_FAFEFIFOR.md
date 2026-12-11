# UNIVERSIDADE FEDERAL DO CEARÁ
## CAMPUS DE QUIXADÁ — CURSO DE REDES DE COMPUTADORES

# PROJETO INTEGRADO DE REDES DE COMPUTADORES
## PROJETO DE REDE — MILESTONE 4
### Documentação técnica e validação do projeto

**Equipe:** Alfredo Borges · Eudásio Santos

**QUIXADÁ — CE · Novembro de 2026**

---

## IDENTIFICAÇÃO

**Instituição atendida:** Faculdade FAFEFIFOR, Quixadá–CE. Documento que registra a documentação do projeto no **NetBox** e a implementação/validação dos cenários no **PNETLab**, com base no Milestone 3 aprovado.

**Classificação das informações:**

| Classe | Significado | Exemplo |
|---|---|---|
| **D** — dado | Informação dos documentos/plantas | VLANs e prefixos do Milestone 3 |
| **E** — estimativa | Dimensionamento sujeito a ajuste | Quantidade de APs; capacidade de portas |
| **H** — hipótese | Premissa adotada por falta de informação | Equivalência firewall real × roteador Linux |
| **P** — pendente | A confirmar | Itens físicos (Wi-Fi, backup, 802.1X) e IPsec real |

---

# 1. INTRODUÇÃO, ESCOPO E VERSÕES DE REFERÊNCIA

## 1.1 Objetivo

Documentar o inventário e os relacionamentos da rede da FAFEFIFOR no **NetBox** (fonte de verdade) e **implementar e validar no PNETLab** os cenários compatíveis com o projeto — VLANs, endereçamento, roteamento inter-VLAN, NAT, DHCP/DNS e políticas de segurança — sem alegar validação de desempenho físico.

## 1.2 Versões de referência

| Documento | Versão | Data | Observação |
|---|---|---|---|
| Milestone 1 | 1.0 | set/2026 | Requisitos e diagnóstico |
| Milestone 2 | 1.0 | dez/2026 | Projeto lógico |
| Milestone 3 | 1.1 | 22/11/2026 | Projeto físico, orçamento e implantação (versão de referência) |

## 1.3 Alterações introduzidas

- Correção da nomenclatura (realinhada ao Milestone 2): `FAF-QXD-[TIPO]-[LOCAL]-NN`.
- Restauração do plano IPv6 por VLAN (`2001:db8:10::/48` como documentação).
- Inclusão do plano de IP público (RFC 5737) e NAT.

## 1.4 Limites do ambiente virtual

O PNETLab emula topologia, endereçamento, VLANs, roteamento, NAT e políticas de filtragem. **Não** representa: desempenho real de hardware, consumo/PoE, comportamento de rádio Wi-Fi, latência física de fibra/cobre, alta disponibilidade de ASIC nem cluster Proxmox real. Tudo que não for representável será marcado como **"não validado"**.

---

# 2. PLANEJAMENTO DA DOCUMENTAÇÃO NO NETBOX

O NetBox é a **fonte documental** do inventário e dos relacionamentos; não configura os equipamentos automaticamente. O cadastro segue as convenções do Milestone 3, de modo que um terceiro localize cada dispositivo, interface, cabo, VLAN e prefixo.

## 2.1 Convenções

| Objeto | Convenção adotada |
|---|---|
| Site | `FAF-QXD` (matriz), `FAF-FIL` (filial) |
| Location | `NAUS`, `T` (térreo), `P1`, `P2` |
| Rack | `RACK-NAUS-01` (42U) |
| Device | `FAF-QXD-[TIPO]-[LOCAL]-NN` (ex.: `FAF-QXD-SW-CORE-01`) |
| Interface switch | `eth1`–`eth48`, `uplink1`/`uplink2` (SFP+ 10G) |
| Interface firewall | `port1`–`port5`, `loopback` |
| VLAN | vid 10–90, nomes do M3 |
| Prefixo | 10.10.0.0/16 (matriz), 10.20.0.0/16 (filial), públicos RFC 5737 |

## 2.2 Objetos cadastrados (resumo)

| Objeto NetBox | Quantidade | Exemplo / origem M3 |
|---|---|---|
| Sites | 2 | FAF-QXD, FAF-FIL (§3.2) |
| Locations | 4 | NAUS, T, P1, P2 (§4.2) |
| Racks | 1 | RACK-NAUS-01 (§4.2) |
| Fabricantes | 6 | Fortinet, Ubiquiti, Dell, Synology, APC, Yealink (§4.4) |
| Device types | 6 | FortiGate 70G, USW-Pro-Max-48, U6+, PowerEdge T360, DS923+ (§4.4) |
| Device roles | 6 | firewall, distribution/access switch, AP, server, NAS |
| Devices | 22 | 2 FW + 2 core + 4 acesso + 9 APs + 2 SRV + 1 NAS + 2 filial |
| Interfaces | 351 | eth1–eth48 + uplinks + filial |
| VLANs | 9 | 10 ADMIN … 90 DMZ (§3.2) |
| Prefixos | 15 | 2 /16 + 10 LAN + 3 públicos (§3.2/3.2.1) |
| IP addresses | 47 | gateways .1, WAN, mgmt, serviços, filial |
| Cabos | 23 | backbone FW↔core↔acesso, servidores, APs |

*Tabela 1 — Resumo de objetos documentados no NetBox (evidências em `evidencias/netbox/*.json`).*

## 2.3 Exemplo de rastreabilidade de objeto

| Objeto NetBox | Identificador | Origem no M3 | Evidência |
|---|---|---|---|
| Device | FAF-QXD-SW-CORE-01 | Projeto físico §4.4 | `devices.json` (tela de dispositivo) |
| Device | FAF-QXD-FW-NAUS-01 | Projeto físico §4.4 | `devices.json` |
| VLAN | vid 30 — LAB-ALUNOS | Projeto lógico §3.2 | `vlans.json` |
| Prefixo | 10.10.30.0/23 | §3.2 | `prefixes.json` |
| IP | 10.10.30.1/23 (gateway) | §3.2 | `ip-addresses.json` |
| Cabo | Core-01 eth2 ↔ SW-T-01 uplink1 | §4.8 | `cables.json` |

---

# 3. INVENTÁRIO E TOPOLOGIA DOCUMENTADOS

## 3.1 Dispositivos

| Dispositivo | Tipo | Papel | Localização / rack |
|---|---|---|---|
| FAF-QXD-FW-NAUS-01 / -02 | FortiGate 70G | Firewall (HA) | NAUS, U42/U41 |
| FAF-QXD-SW-CORE-01 / -02 | USW-Pro-Max-48 | Distribution switch | NAUS, U40/U39 |
| FAF-QXD-SRV-01 / -02 | PowerEdge T360 | Server (Proxmox) | NAUS, U38/U37 |
| FAF-QXD-NAS-01 | DS923+ | NAS | NAUS, U36 |
| FAF-QXD-SW-T-01 | USW-Pro-Max-48-PoE | Access switch | Térreo |
| FAF-QXD-SW-P1-01 / -02 | USW-Pro-Max-48-PoE | Access switch | 1º pavimento |
| FAF-QXD-SW-P2-01 | USW-Pro-Max-48-PoE | Access switch | 2º pavimento |
| FAF-QXD-AP-T/P1/P2-01..03 (9) | U6+ | Access point | Por pavimento |
| FAF-FIL-FW-01 | FortiGate 70G | Firewall (filial) | Filial |
| FAF-FIL-SW-01 | USW-Pro-Max-48-PoE | Access switch (filial) | Filial |

## 3.2 VLANs e prefixos

| VLAN | Nome | Prefixo IPv4 | Gateway |
|---|---|---|---|
| 10 | ADMIN | 10.10.10.0/24 | 10.10.10.1 |
| 20 | DOCENTES | 10.10.20.0/24 | 10.10.20.1 |
| 30 | LAB-ALUNOS | 10.10.30.0/23 | 10.10.30.1 |
| 40 | SERVIDORES | 10.10.40.0/24 | 10.10.40.1 |
| 50 | VOIP | 10.10.50.0/24 | 10.10.50.1 |
| 60 | WIFI-INST | 10.10.60.0/23 | 10.10.60.1 |
| 70 | WIFI-GUEST | 10.10.70.0/23 | 10.10.70.1 |
| 80 | MGMT | 10.10.80.0/24 | 10.10.80.1 |
| 90 | DMZ | 10.10.90.0/24 | 10.10.90.1 |

## 3.3 Endereçamento público (documentado no NetBox)

| Prefixo | Uso |
|---|---|
| 192.0.2.0/30 | WAN1 — ISP 1 (firewall .2, gateway .1) |
| 198.51.100.0/30 | WAN2 — ISP 2 |
| 203.0.113.0/29 | Serviços publicados/NAT (proxy .2, VPN .3, SIP .4) |

## 3.4 Topologia

```
Internet (ISP) ── FW-01/02 (HA) ──(trunk 802.1Q)── SW-CORE-01/02 ── SW-T / SW-P1-01 / SW-P1-02 / SW-P2-01
                                        │                                   │
                                    FW-FIL ── SW-FIL ── FIL-PC           clientes + SRV-01/02 + NAS + LAB-01..08
                                   (VPN IPsec)
```

*Figura 1 — Topologia documentada (NetBox) e reproduzida no PNETLab (28 nós, 9 VLANs, IPv4/IPv6, filial via VPN).*

---

# 4. PLANEJAMENTO DO LABORATÓRIO PNETLAB

## 4.1 Objetivo dos cenários

Validar, em emulação, os itens compatíveis com o projeto lógico: segmentação por VLAN, roteamento inter-VLAN via firewall, NAT de saída, políticas de bloqueio (deny-by-default), DHCP e DNS internos.

## 4.2 Equivalência entre equipamentos reais e virtuais

| Elemento M3 | Elemento PNETLab | Equivalência | Limitação |
|---|---|---|---|
| FortiGate 70G (HA) | Linux + nftables (FW-01/FW-02) + strongSwan | Roteamento, NAT, filtragem inter-VLAN, VPN IPsec | Sem IPS/antimalware/ASIC/throughput real |
| UniFi Pro Max 48 | Docker Ubuntu + Open vSwitch (SW-CORE/access) | 802.1Q trunk/access, L2 | Sem PoE/controladora/portas reais |
| UniFi U6+ (AP) | Não emulado (só a VLAN 60) | — | Wi-Fi/802.1X/rádio não representáveis |
| PowerEdge T360 | Docker Ubuntu (SRV-01/02) | Serviços (DHCP/DNS, Moodle) | Sem cluster Proxmox/HA |
| Synology DS923+ (NAS) | Docker Ubuntu (NAS) | Presença do armazenamento | Sem SHR-2/snapshots reais |
| Kea DHCP + BIND 9 | dnsmasq | DHCP por VLAN + DNS interno | Sem HA/DNSSEC |
| FreePBX | Linux na VLAN 50 | Presença do serviço | Sem RTP/codecs reais |
| Yealink T33G | Linux na VLAN 50 | Endpoint VoIP | Sem PoE/handset |
| Filial (FW-FIL/SW-FIL) | Docker Ubuntu + strongSwan | VPN IPsec site-to-site | Sem CPE/throughput real |

## 4.3 Imagens e recursos

| Imagem | Uso |
|---|---|
| `pnetlab/ubuntu_sv:latest` | FW, FW-FIL, switches, SRV, NAS, ISP, AP |
| `pnetlab/linux-desktop:latest` | clientes (ADMIN, DOCENTE, LAB, VOZ, GUEST, FIL-PC) |

Requisitos: docker `--privileged` (nftables/OVS/strongSwan); o host precisa suportar virtualização aninhada para QEMU (não necessário para nós Docker).

> **Nota de execução:** a imagem `pnetlab/ubuntu_sv` usada no laboratório **não traz o strongSwan instalado**. Por isso, o caminho matriz–filial foi validado por **roteamento simétrico pela WAN** (10.0.0.0/24), com firewall e NAT aplicados nas duas pontas; o **IPsec permanece como configuração reproduzível** em `configs/fw-01.sh` e `configs/fw-fil.sh`. O teste T-12 comprova o encaminhamento e as políticas, mas **não** o estabelecimento do túnel IPsec em si.

---

# 5. IMPLEMENTAÇÃO E CONFIGURAÇÃO

A configuração é **reproduzível** via scripts (arquivos em `pnetlab/configs/`).

## 5.1 Firewall de borda (FW-01, HA)

Executar `bash configs/fw-01.sh`. O script:

1. Habilita roteamento IPv4/IPv6 e cria subinterfaces 802.1Q (`eth2.10`…`eth2.90`) com os gateways `.1` (IPv4 **e** IPv6 `2001:db8:10::/48`).
2. Define rota default via ISP.
3. Configura **strongSwan** (IPsec IKEv2) para a VPN com a filial (10.10.0.0/16 ↔ 10.20.0.0/16).
4. Aplica **nftables** com `policy drop` no *forward* (deny-by-default), liberando apenas:
    - convidados (VLAN 70) → somente Internet;
    - alunos (30) → Internet + Moodle/SIGAA (VLAN 40, portas 80/443/53);
    - docentes (20) → Internet + Moodle + VoIP;
    - admin (10) → Internet + serviços internos + filial;
    - VoIP (50) → Internet/SIP;
    - NAT de saída (masquerade) para 10.10.0.0/16.

## 5.2 Firewall da filial (FW-FIL)

Executar `bash configs/fw-fil.sh`: cria a LAN da filial (10.20.10.0/24 + `2001:db8:20:a::/64`), o túnel IPsec de volta para a matriz e o NAT/firewall da filial. Na validação em PNETLab, como a imagem não possui strongSwan (ver §4.3), o retorno à matriz foi feito por rota estática `10.10.0.0/16 via 10.0.0.2` e o FW-01 roteia `10.20.10.0/24 via 10.0.0.4`, mantendo o tráfego simétrico pela WAN.

## 5.3 DHCP e DNS (SRV-01)

Executar `bash configs/srv.sh`: instala **dnsmasq** com DHCP na VLAN 40 e DNS interno (`moodle.fafefifor.edu.br → 10.10.40.10`).

## 5.4 Switches (core/acesso/filial)

Executar `bash switch.sh "trunk=..." "access=..."` (ou os `switch-*.sh` prontos): cria as VLANs 10–90 e os trunks/access 802.1Q via Open vSwitch.

## 5.5 Reconstrução do laboratório

O passo a passo completo está em `pnetlab/COMO-CONFIGURAR.md` (mapa de qual script em qual nó, ordem e comandos). Configurações completas em `pnetlab/configs/`.

## 5.6 Monitoramento (Zabbix + Grafana, fora do PNETLab)

O monitoramento roda **em máquina dedicada na nuvem**, separado da topologia emulada — coerente com o M3 (§3.9), que prevê Zabbix/Grafana em VM dedicada. Configurado:

| Ferramenta | Endereço | O que foi configurado |
|---|---|---|
| Zabbix 8.0 | `http://100.55.231.141:8080` | 5 host groups (Firewall, Switches, Servidores, Wireless, Filial) e 22 hosts espelhando o NetBox; SNMPv3 (authPriv) nos equipamentos de rede e agente nos servidores |
| Grafana | `http://100.55.231.141:3000` | Datasource Zabbix + dashboard "FAFEFIFOR - Monitoramento da Rede" (hosts e problemas ativos) |

Como o Zabbix está na nuvem e os IPs de gerência (10.10.80.x) são internos ao PNETLab, a coleta dos 22 hosts da rede depende de rota/VPN até o laboratório. Para **validar o pipeline de monitoramento com dados reais**, foram usados três mecanismos que funcionam através da Internet:

1. **Agente ativo (Zabbix agent2)** — instalado na máquina de gerência, com *active checks* para o servidor na nuvem. Coleta **CPU (12,2%), memória (65,5%), uptime, disco e rede reais** (46 itens), provando o envio de métricas através do firewall.
2. **Itens HTTP agent** — o Zabbix consulta endpoints reais (Grafana health, Zabbix Web e Internet), registrando disponibilidade e resposta.
3. **`history.push` (API)** — envio programático de valores (trapper), alternativa para hosts atrás de NAT.

Com isso, o monitoramento não está apenas configurado, mas **validado com coleta real**; os 22 hosts da infraestrutura permanecem cadastrados e passam a reportar quando a rede (ou VPN) estiver acessível ao Zabbix.

---

# 6. PLANO DE TESTES E CRITÉRIOS DE ACEITE

Testes derivados dos requisitos do M1 e das decisões do M2/M3. Cada caso vincula-se a um requisito rastreável (RT-xx).

| Teste | Requisito | Procedimento | Resultado esperado | Evidência |
|---|---|---|---|---|
| T-01 | RT-03 (segmentação) | De ALUNO (VLAN 30), `ping 10.10.10.1` (ADMIN) | Bloqueado (timeout) | saída do ping + regra nftables |
| T-02 | RT-03 / RT-06 | De CONVIDADO (70), `ping 10.10.40.10` (SERVIDORES) | Bloqueado | saída do ping |
| T-03 | RT-01 (Internet) | De ALUNO, `curl` para IP do ISP | Conecta via NAT | `curl` + `nft list ruleset` (masquerade) |
| T-04 | RT-06 (guest isolado) | De CONVIDADO (70), `curl` para o IP do ISP | Conecta via NAT (somente Internet) | `curl` + regra de NAT |
| T-05 | RT-10 (DHCP) | Host na VLAN 30 obtém IP | Concessão <3 s, IP em 10.10.30.x | `ip addr` + lease dnsmasq |
| T-06 | RT-11 (DNS) | `dig moodle.fafefifor.edu.br` | Resolve 10.10.40.20 | saída do dig |
| T-07 | RT-04 (80 PCs) | 2 hosts na VLAN 30 + DHCP + acesso Moodle | Obtêm IP e acessam 10.10.40.20:80 | saídas (representativo) |
| T-08 | RT-12 (auth/AD) | 802.1X/AD | **Não validado** (fora do PNETLab) | — |
| T-09 | RT-07 (VoIP) | De VOZ (50), `curl` para o IP do ISP | Conecta via NAT | `curl` |
| T-10 | RT-03 (segmentação) | De ALUNO (30), `ping` DOCENTE (20) | Bloqueado | saída do ping |
| T-11 | RT-13 (backup) | Restauração de VM | **Não validado** (físico) | — |
| T-12 | RT-08 (VPN filial) | FIL-PC `ping`/HTTP ao servidor Moodle (caminho matriz–filial) | Conecta via VPN/rota | saída do ping/curl + rotas |
| T-13 | RT-02 / RT-03 (IPv6) | LAB-01 `ping6` SRV (permitido) e GUEST `ping6` SRV (bloqueado) | LAB conecta; GUEST bloqueado | saídas do ping6 |

*Tabela 2 — Plano de testes e critérios de aceite.*

**Critérios de aceite:** os limiares do *Network Health Checklist* (Oppenheimer, Cap. 3) são referência diagnóstica; os critérios de aceite são os valores aprovados no M3 (§2.8) — ex.: DHCP <3 s, DNS <50 ms, bloqueio de acesso inter-VLAN conforme política.

---

# 7. EXECUÇÃO, RESULTADOS E ANÁLISE

| Teste | Resultado observado | Status | Desvio / ação |
|---|---|---|---|
| T-01 | ALUNO→ADMIN: 100% packet loss | Aprovado | — |
| T-02 | CONVIDADO→SERVIDOR: 100% packet loss | Aprovado | — |
| T-03 | ALUNO→Internet: HTTP 200 (via NAT) | Aprovado | — |
| T-04 | CONVIDADO→Internet: HTTP 200 | Aprovado | — |
| T-05 | DHCP: lease 10.10.40.148 via dnsmasq | Aprovado | — |
| T-06 | DNS: moodle → 10.10.40.10 | Aprovado | — |
| T-07 | ALUNO→Moodle: HTTP 200 | Aprovado | — |
| T-08 | 802.1X/AD | Não validado | Exige ambiente físico (RADIUS/AD) |
| T-09 | VOZ→Internet: HTTP 200 | Aprovado | — |
| T-10 | ALUNO→DOCENTE: 100% packet loss | Aprovado | — |
| T-11 | Restauração de VM | Não validado | Backup físico (PBS/NAS) |
| T-12 | FIL-PC→SRV-01: ping 0% + HTTP 200 (PNETLab) | Aprovado (rota VPN) | IPsec real não executado (imagem sem strongSwan); rota simétrica pela WAN validada |
| T-13 | LAB→SRV IPv6: 0%; GUEST→SRV IPv6: 100% (PNETLab) | Aprovado | — |

*Tabela 3 — Resultados observados na emulação (saídas reais em `pnetlab/execucao/resultados.txt` — harness Docker — e `pnetlab/execucao/resultados_pnetlab.txt` — execução na topologia de 28 nós). No harness Docker, o rótulo T-12 designava ADMIN→SERVIDOR; na topologia final, T-12 designa a VPN da filial.*

**Análise:** os resultados batem com o esperado da matriz de comunicação do M3 — bloqueios por VLAN funcionaram (deny-by-default no nftables), o NAT de saída permitiu acesso à Internet e o acesso permitido (admin→servidor, aluno→Moodle) foi liberado corretamente. DHCP e DNS internos responderam dentro dos critérios (lease obtido; resolução imediata). No lab final (28 nós) confirmou-se ainda: **T-12** — a filial alcança o servidor da matriz com ping 0% e HTTP 200, agora por **rota simétrica pela WAN** após remover a ponte L2 direta que duplicava o gateway 10.20.10.1; **T-13** — o dual-stack `2001:db8:10::/48` está ativo, com **LAB→SRV IPv6 permitido (0%)** e **GUEST→SRV IPv6 bloqueado (100%)** por `ip6tables`. Permanecem **não validados** apenas **T-08 (802.1X/AD)** e **T-11 (restauração de backup)**, dependentes de recursos físicos. O túnel **IPsec (strongSwan)** não foi executado por ausência do pacote na imagem do PNETLab; o encaminhamento matriz–filial, o NAT e as políticas foram validados por roteamento.

---

# 8. CONSISTÊNCIA ENTRE NETBOX, PNETLAB E MILESTONE 3

| Item | Milestone 3 | NetBox | PNETLab | Conforme? |
|---|---|---|---|---|
| VLAN 10 ADMIN | Prevista | Cadastrada | Configurada | Sim |
| VLAN 30 LAB-ALUNOS | Prevista | Cadastrada | Configurada | Sim |
| VLAN 70 WIFI-GUEST | Prevista | Cadastrada | Configurada | Sim |
| Prefixo 10.10.0.0/16 | Previsto | Cadastrado | Configurado | Sim |
| Prefixo 192.0.2.0/30 (WAN) | Previsto | Cadastrado | Configurado | Sim |
| IPv6 2001:db8:10::/48 | Previsto | Cadastrado | Configurado | Sim |
| FW (FAF-QXD-FW-NAUS-01) | Previsto | Device + interfaces | FW-01 (Linux nftables) | Sim |
| Core (FAF-QXD-SW-CORE-01) | Previsto | Device + interfaces | SW-CORE-01 (OVS) | Sim |
| NAT de saída | Previsto (§3.2.1) | IP 203.0.113.1 cadastrado | masquerade | Sim |
| Filial (FAF-FIL-FW-01/SW-01) | Prevista | Device cadastrado | FW-FIL/SW-FIL + VPN | Sim |
| VPN matriz–filial | Prevista | — | Rota VPN pela WAN (IPsec previsto em `configs/`) | Sim (rota emulada) |
| Wi-Fi / APs | Previsto | Device cadastrado | Não emulado | Não validável |

*Tabela 4 — Matriz de conformidade entre os três artefatos.*

---

# 9. LIMITAÇÕES, CONCLUSÕES E ENTREGA TÉCNICA

## 9.1 Limitações da emulação

- **Hardware/desempenho:** não valida throughput, PoE, consumo, ASIC nem latência física.
- **Wi-Fi/802.1X/rádio:** não representáveis no PNETLab.
- **Cluster Proxmox/HA de VM e NAS (SHR-2/snapshots):** fora do alcance da emulação.
- **IPS/antimalware (UTP) e DNSSEC:** recursos do equipamento físico não reproduzidos.

## 9.2 Conclusão

A documentação no NetBox está **completa e coerente** com o Milestone 3 (22 dispositivos, 9 VLANs, 15 prefixos, 47 IPs, 23 cabos — incluindo a filial), servindo como fonte de verdade. O laboratório PNETLab é **reproduzível** e cobre os cenários compatíveis (VLANs, roteamento, NAT, políticas, DHCP/DNS, IPv4/IPv6 e conectividade com a filial). Os testes de segmentação e bloqueio validam a matriz de comunicação do M3; a filial (T-12) e o dual-stack IPv6 (T-13) foram **executados e aprovados** no lab de 28 nós. O que é físico (Wi-Fi, desempenho, backup real) e o **túnel IPsec propriamente dito** (ausente na imagem do PNETLab, validado por roteamento) permanecem **não validados** e listados como pendência para a implantação.

## 9.3 Entrega técnica

| Artefato | Localização |
|---|---|
| Evidências NetBox (JSON) | `milestone4/evidencias/netbox/` |
| Lab PNETLab (.unl + zip) | `milestone4/pnetlab/fafefifor-m4.unl` / `.zip` |
| Configurações (FW, switches, SRV) | `milestone4/pnetlab/configs/` |
| Guia de configuração | `milestone4/pnetlab/COMO-CONFIGURAR.md` |
| Emulação executada (resultados) | `milestone4/pnetlab/execucao/resultados.txt` (harness Docker) + `resultados_pnetlab.txt` (topologia 28 nós) |

---

# 10. APÊNDICES E REFERÊNCIAS

## 10.1 Apêndice — evidências

- `devices.json`, `vlans.json`, `prefixes.json`, `ip-addresses.json`, `cables.json` (exportações do NetBox, incluindo a filial).
- `fw-01.sh`, `fw-fil.sh`, `switch-*.sh`, `srv.sh`, `clientes.sh` (configurações reproduzíveis).
- Resultados da execução no PNETLab: `pnetlab/execucao/resultados_pnetlab.txt` (saídas de `ping`/`curl`/`ping6`, rotas, NAT e regras `iptables`/`ip6tables`).

## 10.2 Referências

- OPPENHEIMER, Priscilla. *Top-Down Network Design*. 3. ed. Cisco Press, 2011. Capítulos 12–14.
- Documentação oficial NetBox (IPAM/DCIM). https://netboxlabs.com/docs/
- Documentação PNETLab. https://www.pnetlab.com/
- BORGES, Alfredo; SANTOS, Eudásio. *Projeto de Rede: Milestones 1–3*. UFC Campus de Quixadá, 2026.
