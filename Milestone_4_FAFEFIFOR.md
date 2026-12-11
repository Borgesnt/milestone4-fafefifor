# UNIVERSIDADE FEDERAL DO CEARÁ
## CAMPUS DE QUIXADÁ · CURSO DE REDES DE COMPUTADORES

# PROJETO INTEGRADO DE REDES DE COMPUTADORES
## PROJETO DE REDE: MILESTONE 4
### Documentação técnica e validação do projeto

**Equipe:** Alfredo Borges · Eudásio Santos

**QUIXADÁ, CE · Dezembro de 2026**

---

## IDENTIFICAÇÃO

**Instituição atendida:** Faculdade FAFEFIFOR, Quixadá (CE).

Este documento registra duas entregas feitas a partir do Milestone 3 aprovado: o cadastro da rede no NetBox e a implementação dos cenários de teste no PNETLab.

**Classificação das informações:**

| Classe | Significado | Exemplo |
|---|---|---|
| **D** (dado) | Informação dos documentos e plantas | VLANs e prefixos do Milestone 3 |
| **E** (estimativa) | Dimensionamento sujeito a ajuste | Quantidade de APs; capacidade de portas |
| **H** (hipótese) | Premissa adotada por falta de informação | Equivalência firewall real × roteador Linux |
| **P** (pendente) | A confirmar | Itens físicos (Wi-Fi, backup, 802.1X) e IPsec real |

---

# 1. INTRODUÇÃO, ESCOPO E VERSÕES DE REFERÊNCIA

## 1.1 Objetivo

O Milestone 4 tem dois objetivos. O primeiro é cadastrar no NetBox o inventário da FAFEFIFOR e as ligações entre os equipamentos: dispositivos, interfaces, cabos, VLANs, prefixos e endereços. O segundo é montar no PNETLab um laboratório com a mesma topologia lógica e testar nele VLANs, endereçamento, roteamento entre VLANs, NAT, DHCP, DNS e regras de firewall. O laboratório não mede desempenho de hardware, e nenhum resultado deste documento deve ser lido nesse sentido.

## 1.2 Versões de referência

| Documento | Versão | Data | Observação |
|---|---|---|---|
| Milestone 1 | 1.0 | set/2026 | Requisitos e diagnóstico |
| Milestone 2 | 1.0 | dez/2026 | Projeto lógico |
| Milestone 3 | 1.1 | 22/11/2026 | Projeto físico, orçamento e implantação (versão de referência) |

## 1.3 Alterações em relação ao Milestone 3

- Nomenclatura dos dispositivos realinhada ao padrão do Milestone 2: `FAF-QXD-[TIPO]-[LOCAL]-NN`.
- Plano IPv6 por VLAN restaurado, com o prefixo de documentação `2001:db8:10::/48`.
- Inclusão do plano de IP público (faixas da RFC 5737) e das regras de NAT.

## 1.4 Limites do ambiente virtual

O PNETLab reproduz topologia, endereçamento, VLANs, roteamento, NAT e filtragem de pacotes. Ele não reproduz desempenho de hardware, consumo e PoE, rádio Wi-Fi, latência de fibra ou cobre, redundância em ASIC nem um cluster Proxmox. Os itens que dependem desses recursos aparecem nas tabelas como **não validado**.

---

# 2. PLANEJAMENTO DA DOCUMENTAÇÃO NO NETBOX

O NetBox guarda o inventário e as ligações da rede, mas não configura os equipamentos. O cadastro segue as convenções do Milestone 3, para que qualquer pessoa da equipe de TI encontre um dispositivo, uma interface, um cabo, uma VLAN ou um prefixo pelo nome.

## 2.1 Convenções

| Objeto | Convenção adotada |
|---|---|
| Site | `FAF-QXD` (matriz), `FAF-FIL` (filial) |
| Location | `NAUS`, `T` (térreo), `P1`, `P2` |
| Rack | `RACK-NAUS-01` (42U) |
| Device | `FAF-QXD-[TIPO]-[LOCAL]-NN` (ex.: `FAF-QXD-SW-CORE-01`) |
| Interface de switch | `eth1` a `eth48`, `uplink1`/`uplink2` (SFP+ 10G) |
| Interface de firewall | `port1` a `port5`, `loopback` |
| VLAN | VID 10 a 90, com os nomes do M3 |
| Prefixo | 10.10.0.0/16 (matriz), 10.20.0.0/16 (filial), públicos da RFC 5737 |

## 2.2 Objetos cadastrados

| Objeto NetBox | Quantidade | Exemplo / origem no M3 |
|---|---|---|
| Sites | 2 | FAF-QXD, FAF-FIL (§3.2) |
| Locations | 4 | NAUS, T, P1, P2 (§4.2) |
| Racks | 1 | RACK-NAUS-01 (§4.2) |
| Fabricantes | 6 | Fortinet, Ubiquiti, Dell, Synology, APC, Yealink (§4.4) |
| Device types | 6 | FortiGate 70G, USW-Pro-Max-48, U6+, PowerEdge T360, DS923+ (§4.4) |
| Device roles | 6 | firewall, distribution/access switch, AP, server, NAS |
| Devices | 22 | 2 FW + 2 core + 4 acesso + 9 APs + 2 SRV + 1 NAS + 2 filial |
| Interfaces | 351 | eth1 a eth48 + uplinks + filial |
| VLANs | 9 | 10 ADMIN a 90 DMZ (§3.2) |
| Prefixos | 15 | 2 /16 + 10 LAN + 3 públicos (§3.2 e §3.2.1) |
| IP addresses | 47 | gateways .1, WAN, gerência, serviços, filial |
| Cabos | 23 | backbone FW ↔ core ↔ acesso, servidores, APs |

*Tabela 1: Objetos cadastrados no NetBox. As exportações estão em `evidencias/netbox/*.json`.*

## 2.3 Exemplo de rastreabilidade

Cada objeto cadastrado pode ser ligado à seção do M3 que o define e ao arquivo exportado do NetBox:

| Objeto NetBox | Identificador | Origem no M3 | Evidência |
|---|---|---|---|
| Device | FAF-QXD-SW-CORE-01 | Projeto físico §4.4 | `devices.json` |
| Device | FAF-QXD-FW-NAUS-01 | Projeto físico §4.4 | `devices.json` |
| VLAN | VID 30, LAB-ALUNOS | Projeto lógico §3.2 | `vlans.json` |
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

| VLAN | Nome | Prefixo IPv4 | Gateway | Prefixo IPv6 |
|---|---|---|---|---|
| 10 | ADMIN | 10.10.10.0/24 | 10.10.10.1 | 2001:db8:10:a::/64 |
| 20 | DOCENTES | 10.10.20.0/24 | 10.10.20.1 | 2001:db8:10:14::/64 |
| 30 | LAB-ALUNOS | 10.10.30.0/23 | 10.10.30.1 | 2001:db8:10:1e::/64 |
| 40 | SERVIDORES | 10.10.40.0/24 | 10.10.40.1 | 2001:db8:10:28::/64 |
| 50 | VOIP | 10.10.50.0/24 | 10.10.50.1 | 2001:db8:10:32::/64 |
| 60 | WIFI-INST | 10.10.60.0/23 | 10.10.60.1 | 2001:db8:10:3c::/64 |
| 70 | WIFI-GUEST | 10.10.70.0/23 | 10.10.70.1 | 2001:db8:10:46::/64 |
| 80 | MGMT | 10.10.80.0/24 | 10.10.80.1 | 2001:db8:10:50::/64 |
| 90 | DMZ | 10.10.90.0/24 | 10.10.90.1 | 2001:db8:10:5a::/64 |

A filial usa 10.20.0.0/16; a LAN cadastrada é 10.20.10.0/24 (IPv6 `2001:db8:20:a::/64`).

## 3.3 Endereçamento público

| Prefixo | Uso |
|---|---|
| 192.0.2.0/30 | WAN1, ISP 1 (firewall .2, gateway .1) |
| 198.51.100.0/30 | WAN2, ISP 2 |
| 203.0.113.0/29 | Serviços publicados por NAT (proxy .2, VPN .3, SIP .4) |

## 3.4 Topologia

A Figura 1 mostra a topologia montada no PNETLab. Ela segue o NetBox, com as simplificações descritas na seção 4.2: um AP no lugar dos nove, e a WAN dos dois provedores reduzida a um único segmento 10.0.0.0/24.

![Figura 1](topologia/topologia_fafefifor_m4.png)

*Figura 1: Topologia do laboratório PNETLab (28 nós, 9 VLANs, IPv4/IPv6 e filial). O arquivo editável está em `topologia/topologia_fafefifor_m4.drawio`.*

---

# 4. PLANEJAMENTO DO LABORATÓRIO PNETLAB

## 4.1 Objetivo dos cenários

Os cenários testam o que o projeto lógico define e o PNETLab consegue reproduzir: separação por VLAN, roteamento entre VLANs no firewall, NAT de saída, política de bloqueio padrão (tudo bloqueado, exceto o que a matriz de comunicação libera), DHCP e DNS internos.

## 4.2 Equivalência entre equipamentos reais e virtuais

| Elemento M3 | Elemento PNETLab | O que é reproduzido | Limitação |
|---|---|---|---|
| FortiGate 70G (HA) | Linux com nftables/iptables (FW-01/FW-02) e strongSwan | Roteamento, NAT, filtragem entre VLANs, VPN IPsec | Sem IPS, antimalware, ASIC ou throughput real |
| UniFi Pro Max 48 | Docker Ubuntu com Linux bridge VLAN-aware (core e acesso) | Trunk e access 802.1Q | Sem PoE, controladora ou portas físicas |
| UniFi U6+ (AP) | Um nó na VLAN 60 | Presença da VLAN Wi-Fi | Rádio, Wi-Fi e 802.1X não reproduzíveis |
| PowerEdge T360 | Docker Ubuntu (SRV-01/02) | Serviços (DHCP/DNS, Moodle) | Sem cluster Proxmox ou HA |
| Synology DS923+ (NAS) | Docker Ubuntu (NAS) | Presença do armazenamento | Sem SHR-2 ou snapshots |
| Kea DHCP + BIND 9 | dnsmasq | DHCP e DNS interno | Sem HA ou DNSSEC |
| FreePBX / Yealink T33G | Host Linux na VLAN 50 (VOZ) | Endpoint na VLAN de voz | Sem RTP, codecs, PoE ou telefone |
| Filial (FW-FIL/SW-FIL) | Docker Ubuntu com strongSwan | VPN IPsec site a site | Sem CPE ou throughput real |

No laboratório, as VLANs 30, 60 e 70 usam máscara /24 em vez da /23 do projeto. A diferença não muda os testes de filtragem, mas o NetBox continua com a máscara /23.

## 4.3 Imagens e recursos

| Imagem | Uso |
|---|---|
| `pnetlab/ubuntu_sv:latest` | FW, FW-FIL, switches, SRV, NAS, ISP, AP |
| `pnetlab/linux-desktop:latest` | Clientes (ADMIN, DOCENTE, LAB, VOZ, GUEST, FIL-PC) |

Os nós Docker rodam com `--privileged`, exigido por nftables/iptables, Linux bridge VLAN-aware e strongSwan (quando instalado). Nós QEMU exigiriam virtualização aninhada no host, mas nenhum foi usado.

> **Nota de execução:** a imagem `pnetlab/ubuntu_sv` não traz o strongSwan instalado. Por isso, o tráfego entre matriz e filial foi testado com rotas estáticas pela WAN (10.0.0.0/24), com firewall e NAT ativos nas duas pontas. A configuração IPsec continua nos scripts `configs/fw-01.sh` e `configs/fw-fil.sh`, pronta para uma imagem que tenha o pacote. O teste T-12 comprova o encaminhamento e as regras, mas não o estabelecimento do túnel.

---

# 5. IMPLEMENTAÇÃO E CONFIGURAÇÃO

Cada nó é configurado por um script em `pnetlab/configs/`, o que permite refazer o laboratório do zero.

## 5.1 Firewall de borda (FW-01)

O script `configs/fw-01.sh` executa quatro etapas:

1. Ativa o roteamento IPv4/IPv6 e cria as subinterfaces 802.1Q `eth2.10` a `eth2.90`, cada uma com o gateway `.1` da VLAN em IPv4 e IPv6.
2. Define a rota padrão para o ISP (10.0.0.1).
3. Configura o strongSwan (IPsec IKEv2) para a VPN com a filial (10.10.0.0/16 ↔ 10.20.0.0/16).
4. Aplica as regras de firewall com política `drop` na cadeia *forward*. Ficam liberados apenas:
    - convidados (VLAN 70): somente Internet;
    - alunos (30): Internet e Moodle/SIGAA na VLAN 40 (portas 80, 443 e 53);
    - docentes (20): Internet, Moodle e VoIP;
    - administração (10): Internet, serviços internos e filial;
    - VoIP (50): Internet e SIP;
    - NAT de saída (masquerade) para 10.10.0.0/16.

O script escreve as regras em nftables. No nó do PNETLab, a saída registrada em `resultados_pnetlab.txt` mostra as mesmas regras no formato iptables/ip6tables.

## 5.2 Firewall da filial (FW-FIL)

O script `configs/fw-fil.sh` cria a LAN da filial (10.20.10.0/24 e `2001:db8:20:a::/64`), o túnel IPsec para a matriz e as regras de NAT e firewall da filial. Sem strongSwan na imagem (seção 4.3), o FW-FIL usou o endereço 10.0.0.4 na WAN e a rota `10.10.0.0/16 via 10.0.0.2`. No sentido inverso, o FW-01 recebeu a rota `10.20.10.0/24 via 10.0.0.4`, o que mantém o tráfego simétrico.

## 5.3 DHCP e DNS (SRV-01)

O script `configs/srv.sh` instala o dnsmasq com DHCP na VLAN 40 e o registro DNS interno `moodle.fafefifor.edu.br → 10.10.40.10`. Na topologia de 28 nós, o SRV-01 recebeu o endereço 10.10.40.41, e os testes T-07 e T-12 usam esse endereço.

## 5.4 Switches (core, acesso e filial)

Os scripts `switch-*.sh` de referência criam as VLANs 10 a 90 e as portas trunk/access 802.1Q. No runtime validado, a implementação equivalente usa Linux bridge VLAN-aware (`bridge vlan`); o resultado 802.1Q é o mesmo. O script genérico `switch.sh "trunk=..." "access=..."` aceita qualquer combinação de portas.

## 5.5 Reconstrução do laboratório

O arquivo `pnetlab/COMO-CONFIGURAR.md` indica qual script vai em qual nó e a ordem de execução: switches, FW-01, FW-FIL, servidores e ISP, e por fim os clientes.

## 5.6 Monitoramento (Zabbix e Grafana, fora do PNETLab)

Conforme o M3 (§3.9), o monitoramento roda em uma máquina separada, aqui hospedada em nuvem.

| Ferramenta | Endereço | Configuração |
|---|---|---|
| Zabbix 8.0 | `http://100.55.231.141:8080` | 5 grupos de hosts (Firewall, Switches, Servidores, Wireless, Filial) e 22 hosts iguais aos do NetBox; SNMPv3 (authPriv) nos equipamentos de rede e agente nos servidores |
| Grafana | `http://100.55.231.141:3000` | Fonte de dados Zabbix e painel "FAFEFIFOR - Monitoramento da Rede" (hosts e problemas ativos) |

Os endereços de gerência (10.10.80.x) só existem dentro do PNETLab, então o Zabbix na nuvem não alcança os 22 hosts sem uma rota ou VPN até o laboratório. Para testar a coleta mesmo assim, foram usados três mecanismos que funcionam pela Internet:

1. **Zabbix agent2 em modo ativo**, instalado na máquina de gerência. O agente envia 46 itens ao servidor, entre eles CPU (12,2%), memória (65,5%), uptime, disco e rede. Isso mostra que as métricas atravessam o firewall.
2. **Itens HTTP agent**, que consultam o health check do Grafana, a interface web do Zabbix e um endereço da Internet, registrando disponibilidade e tempo de resposta.
3. **API `history.push`**, que envia valores para itens do tipo trapper. É a opção para hosts atrás de NAT.

Os 22 hosts da rede continuam cadastrados e começam a enviar dados quando houver rota ou VPN entre o laboratório e o Zabbix.

---

# 6. PLANO DE TESTES E CRITÉRIOS DE ACEITE

Os testes vêm dos requisitos do M1 e das decisões do M2 e M3. Cada caso aponta para um requisito (RT-xx).

| Teste | Requisito | Procedimento | Resultado esperado | Evidência |
|---|---|---|---|---|
| T-01 | RT-03 (segmentação) | De ALUNO (VLAN 30), `ping` para ADMIN (VLAN 10) | Bloqueado | Saída do ping + regra de firewall |
| T-02 | RT-03 / RT-06 | De CONVIDADO (70), `ping` para o SRV-01 (VLAN 40) | Bloqueado | Saída do ping |
| T-03 | RT-01 (Internet) | De ALUNO, `curl` para o IP do ISP | Conecta via NAT | `curl` + regra de masquerade |
| T-04 | RT-06 (convidado isolado) | De CONVIDADO, `curl` para o IP do ISP | Conecta via NAT, somente Internet | `curl` + regra de NAT |
| T-05 | RT-10 (DHCP) | Cliente DHCP de teste na VLAN 40 | Concessão em até 3 s na faixa 10.10.40.100–150 | `udhcpc` + `ip addr` |
| T-06 | RT-11 (DNS) | Resolver `moodle.fafefifor.edu.br` | 10.10.40.10 | Saída da consulta |
| T-07 | RT-04 (laboratórios) | De LAB-01 (VLAN 30), acessar o Moodle no SRV-01 | HTTP 200 | Saída do `curl` |
| T-08 | RT-12 (autenticação/AD) | 802.1X com AD | **Não validado** (fora do PNETLab) | — |
| T-09 | RT-07 (VoIP) | De VOZ (50), `curl` para o IP do ISP | Conecta via NAT | `curl` |
| T-10 | RT-03 (segmentação) | De ALUNO (30), `ping` para DOCENTE (20) | Bloqueado | Saída do ping |
| T-11 | RT-13 (backup) | Restauração de VM | **Não validado** (exige hardware) | — |
| T-12 | RT-08 (VPN filial) | De FIL-PC, `ping` e HTTP para o SRV-01 | Conecta pelo caminho matriz–filial | Saída do ping/curl + rotas |
| T-13 | RT-02 / RT-03 (IPv6) | `ping6` de LAB-01 e de GUEST para o SRV-01 | LAB conecta; GUEST bloqueado | Saídas do ping6 |

*Tabela 2: Plano de testes e critérios de aceite.*

**Critérios de aceite:** os valores aprovados no M3 (§2.8), como DHCP em menos de 3 s, DNS em menos de 50 ms e bloqueio entre VLANs conforme a política. Os limiares do *Network Health Checklist* (Oppenheimer, cap. 3) servem só como referência de diagnóstico.

---

# 7. EXECUÇÃO, RESULTADOS E ANÁLISE

Os testes rodaram em dois ambientes. A maior parte foi executada na topologia de 28 nós do PNETLab (`pnetlab/execucao/resultados_pnetlab.txt`, coleta de 08/12/2026). DHCP e DNS foram testados antes, em uma montagem menor com contêineres Docker (`pnetlab/execucao/resultados.txt`). Na topologia de 28 nós, os clientes usaram IP fixo (`configs/clientes.sh`).

| Teste | Resultado observado | Ambiente | Status |
|---|---|---|---|
| T-01 | LAB-01 → ADMIN: 100% de perda | PNETLab | Aprovado |
| T-02 | GUEST → SRV-01: 100% de perda | PNETLab | Aprovado |
| T-03 | LAB-01 → Internet: página do ISP via NAT | PNETLab | Aprovado |
| T-04 | GUEST → Internet: página do ISP via NAT | PNETLab | Aprovado |
| T-05 | Concessão de 10.10.40.148 pelo dnsmasq | Docker | Aprovado |
| T-06 | `moodle.fafefifor.edu.br` → 10.10.40.10 | Docker | Aprovado |
| T-07 | LAB-01 → Moodle (10.10.40.41): página retornada | PNETLab | Aprovado |
| T-08 | 802.1X/AD | — | Não validado (exige RADIUS/AD) |
| T-09 | VOZ → Internet: página do ISP via NAT | PNETLab | Aprovado |
| T-10 | LAB-01 → DOCENTE: 100% de perda | PNETLab | Aprovado |
| T-11 | Restauração de VM | — | Não validado (exige PBS/NAS físico) |
| T-12 | FIL-PC → SRV-01: ping sem perda e página do Moodle | PNETLab | Aprovado por rota; túnel IPsec não testado |
| T-13 | LAB-01 → SRV-01 IPv6: 0% de perda; GUEST → SRV-01 IPv6: 100% de perda | PNETLab | Aprovado |

*Tabela 3: Resultados observados. As saídas completas estão nos dois arquivos citados acima.*

**Análise.** Os bloqueios T-01, T-02 e T-10 confirmam que a política padrão de bloqueio do firewall separa as VLANs conforme a matriz de comunicação do M3. Os acessos liberados também funcionaram: T-03, T-04 e T-09 saíram para a Internet pelo NAT, e T-07 alcançou o Moodle a partir da VLAN dos laboratórios. O mesmo comportamento aparece em IPv6 (T-13): o bloqueio de GUEST vale também para o tráfego em `2001:db8:10::/48`.

No caso da filial (T-12), a primeira montagem ligava a LAN da filial à matriz por uma ponte L2, o que duplicava o gateway 10.20.10.1. Com a ponte removida, o tráfego passou a seguir rotas estáticas pela WAN nos dois sentidos, e o FIL-PC alcançou o SRV-01 sem perda.

Ficam sem validação T-08 (802.1X/AD) e T-11 (restauração de backup), que dependem de recursos físicos, e o túnel IPsec, porque a imagem do PNETLab não tem o strongSwan.

---

# 8. CONSISTÊNCIA ENTRE NETBOX, PNETLAB E MILESTONE 3

| Item | Milestone 3 | NetBox | PNETLab | Conforme? |
|---|---|---|---|---|
| VLAN 10 ADMIN | Prevista | Cadastrada | Configurada | Sim |
| VLAN 30 LAB-ALUNOS | Prevista (/23) | Cadastrada (/23) | Configurada (/24) | Sim, com máscara reduzida no laboratório |
| VLAN 70 WIFI-GUEST | Prevista (/23) | Cadastrada (/23) | Configurada (/24) | Sim, com máscara reduzida no laboratório |
| Prefixo 10.10.0.0/16 | Previsto | Cadastrado | Configurado | Sim |
| Prefixo 192.0.2.0/30 (WAN) | Previsto | Cadastrado | Substituído por 10.0.0.0/24 | Parcial (WAN simulada) |
| IPv6 2001:db8:10::/48 | Previsto | Cadastrado | Configurado | Sim |
| FW (FAF-QXD-FW-NAUS-01) | Previsto | Device + interfaces | FW-01 (Linux) | Sim |
| Core (FAF-QXD-SW-CORE-01) | Previsto | Device + interfaces | SW-CORE-01 (Linux bridge VLAN-aware) | Sim |
| NAT de saída | Previsto (§3.2.1) | IP 203.0.113.1 cadastrado | Masquerade na WAN | Sim |
| Filial (FAF-FIL-FW-01/SW-01) | Prevista | Devices cadastrados | FW-FIL e SW-FIL | Sim |
| VPN matriz–filial | Prevista | — | Rota estática pela WAN; IPsec nos scripts | Parcial (túnel não testado) |
| Wi-Fi / APs | Previsto (9 APs) | Devices cadastrados | 1 nó na VLAN 60, sem rádio | Não validável |

*Tabela 4: Conformidade entre M3, NetBox e PNETLab.*

---

# 9. LIMITAÇÕES, CONCLUSÕES E ENTREGA TÉCNICA

## 9.1 Limitações da emulação

- **Hardware e desempenho:** throughput, PoE, consumo, ASIC e latência física não são medidos.
- **Wi-Fi, 802.1X e rádio:** não reproduzíveis no PNETLab.
- **Cluster Proxmox, HA de VMs e NAS (SHR-2, snapshots):** fora do alcance da emulação.
- **IPS, antimalware e DNSSEC:** recursos do equipamento físico, não reproduzidos.

## 9.2 Conclusão

O NetBox tem os 22 dispositivos, 9 VLANs, 15 prefixos, 47 endereços IP e 23 cabos previstos no Milestone 3, incluindo a filial. O laboratório no PNETLab pode ser refeito a partir dos scripts e cobre VLANs, roteamento, NAT, regras de firewall, DHCP, DNS, IPv4/IPv6 e o acesso da filial. Dos 13 testes, 11 foram aprovados. Os dois restantes (802.1X/AD e restauração de backup) e o túnel IPsec ficam como pendências para a implantação física, junto com tudo o que depende de hardware: Wi-Fi e desempenho.

## 9.3 Entrega técnica

| Artefato | Localização |
|---|---|
| Evidências do NetBox (JSON) | `milestone4/evidencias/netbox/` |
| Topologia (draw.io e PNG) | `milestone4/topologia/` |
| Laboratório PNETLab (.unl e .zip) | `milestone4/pnetlab/fafefifor-m4.unl` / `.zip` |
| Configurações (FW, switches, SRV) | `milestone4/pnetlab/configs/` |
| Guia de configuração | `milestone4/pnetlab/COMO-CONFIGURAR.md` |
| Resultados dos testes | `milestone4/pnetlab/execucao/resultados_pnetlab.txt` (28 nós) e `resultados.txt` (Docker) |

---

# 10. APÊNDICES E REFERÊNCIAS

## 10.1 Apêndice: evidências

- `devices.json`, `vlans.json`, `prefixes.json`, `ip-addresses.json`, `cables.json`: exportações do NetBox, incluindo a filial.
- `fw-01.sh`, `fw-fil.sh`, `switch-*.sh`, `srv.sh`, `clientes.sh`: scripts de configuração dos nós.
- `pnetlab/execucao/resultados_pnetlab.txt`: saídas de `ping`, `curl` e `ping6`, rotas, NAT e regras `iptables`/`ip6tables` da topologia de 28 nós.

## 10.2 Referências

- OPPENHEIMER, Priscilla. *Top-Down Network Design*. 3. ed. Cisco Press, 2011. Capítulos 12 a 14.
- NETBOX LABS. Documentação oficial do NetBox (IPAM/DCIM). Disponível em: https://netboxlabs.com/docs/.
- PNETLAB. Documentação do PNETLab. Disponível em: https://www.pnetlab.com/.
- BORGES, Alfredo; SANTOS, Eudásio. *Projeto de Rede: Milestones 1 a 3*. UFC, Campus de Quixadá, 2026.
