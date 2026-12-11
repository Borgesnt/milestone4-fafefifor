# PLANO DE CONEXÕES POR PAVIMENTO (FAFEFIFOR)

Mapeamento físico completo: entrada de cada pavimento (backbone) e conexões porta↔tomada.
Fonte: NetBox (http://44.218.198.170:8000) — dispositivos, interfaces, cabos e rótulos de tomada.

## 1. Entrada de cada pavimento (backbone de fibra)

| Pavimento | Switch de acesso | Chegada da fibra (origem → porta) | Meio |
|---|---|---|---|
| Térreo | FAF-QXD-SW-T-01 | Core-01 eth2 → uplink1 · Core-02 eth2 → uplink2 | Fibra OM4 (2 vias) |
| 1º pavimento | FAF-QXD-SW-P1-01 | Core-01 eth3 → uplink1 · Core-02 eth3 → uplink2 | Fibra OM4 (2 vias) |
| 1º pavimento | FAF-QXD-SW-P1-02 | Core-01 eth4 → uplink1 · Core-02 eth4 → uplink2 | Fibra OM4 (2 vias) |
| 2º pavimento | FAF-QXD-SW-P2-01 | Core-01 eth5 → uplink1 · Core-02 eth5 → uplink2 | Fibra OM4 (2 vias) |

**NAUS (núcleo):** o par de firewalls FortiGate conecta aos core switches (FW-01 port4 → Core-01 uplink1; FW-02 port4 → Core-02 uplink1), e os core se interligam (Core-01 uplink2 ↔ Core-02 uplink2).

**Chegada do provedor:** os dois links de Internet entram pelo DIO no NAUS e terminam nas WAN1/WAN2 do FortiGate (192.0.2.2/30 e 198.51.100.2/30).

## 2. Conexões porta ↔ tomada (horizontal)

| Switch | Portas | Tomadas | Destino |
|---|---|---|---|
| SW-P1-01 | eth1–eth40 | P001–P040 | PCs dos laboratórios 1 e 2 (1º pav) |
| SW-P1-02 | eth1–eth40 | P041–P080 | PCs dos laboratórios 3 e 4 (1º pav) |
| SW-T-01 | eth1–eth29 | P081–P109 | Pontos administrativos (térreo) |
| SW-T-01 | eth30–eth33 | P149–P152 | Impressoras (térreo) |
| SW-T-01 | eth34–eth43 | P110–P119 | Telefones IP (térreo) |
| SW-P2-01 | eth1–eth20 | P120–P139 | Telefones IP (2º pav) |

## 3. Pontos de acesso (APs, já cabeado)

| AP | Switch / porta | Tomada |
|---|---|---|
| FAF-QXD-AP-T-01..03 | SW-T-01 eth10–eth12 | P140–P142 |
| FAF-QXD-AP-P1-01..02 | SW-P1-01 eth10–eth11 | P143–P144 |
| FAF-QXD-AP-P1-03 | SW-P1-02 eth10 | P145 |
| FAF-QXD-AP-P2-01..03 | SW-P2-01 eth10–eth12 | P146–P148 |

## 4. Servidores e armazenamento (NAUS)

| Equipamento | Conexão | VLAN |
|---|---|---|
| SRV-01 (10.10.40.11) | Core-01 eth6 ↔ eth1 | 40 |
| SRV-02 (10.10.40.12) | Core-02 eth6 ↔ eth1 | 40 |
| NAS (10.10.40.51) | Core-01 eth7 ↔ eth1 | 40 |

## 5. Filial

| Equipamento | Conexão | IP |
|---|---|---|
| FAF-FIL-FW-01 | port1 = WAN (10.0.0.3) · port2 = LAN filial (10.20.10.1) | — |
| FAF-FIL-SW-01 | uplink1 → FW-FIL | — |

---

**Resumo:** 22 dispositivos · 372 interfaces · 23 cabos · 152 tomadas rotuladas (P001–P152) · entrada de fibra documentada por pavimento. Tudo coerente com o M3 (§4.3) e reproduzido no PNETLab.
