import json, urllib.request, urllib.error, sys

BASE = "http://localhost:8000/api"
TOKEN = "CHANGE_ME_TOKEN"
IDS = json.load(open("/tmp/opencode/m4/ids_stage4.json"))

def req(method, path, data=None):
    url = BASE + path
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(url, data=body, method=method)
    r.add_header("Authorization", "Token " + TOKEN)
    r.add_header("Content-Type","application/json"); r.add_header("Accept","application/json")
    try:
        with urllib.request.urlopen(r) as resp: return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("ERRO", method, path, e.code, e.read().decode()[:400]); sys.exit(1)

def post(p,d): return req("POST",p,d)

def mkip(address, status="active", desc="", role=None, devkey=None, ifname=None, dns=None):
    d = {"address": address, "status": status, "description": desc}
    if role: d["role"] = role
    if dns: d["dns_name"] = dns
    if devkey:
        d["assigned_object_type"] = "dcim.interface"
        d["assigned_object_id"] = IDS["if_%s_%s"%(devkey,ifname)]
    x = post("/ipam/ip-addresses/", d)
    return x["id"]

# WAN (no firewall)
mkip("192.0.2.2/30", desc="WAN1 - ISP 1 (FortiGate HA VIP)", devkey="FAF-QXD-FW-NAUS-01", ifname="port1")
mkip("198.51.100.2/30", desc="WAN2 - ISP 2 (FortiGate HA VIP)", devkey="FAF-QXD-FW-NAUS-01", ifname="port2")

# Gateways .1 por VLAN
gw = {10:"10.10.10.1/24",20:"10.10.20.1/24",30:"10.10.30.1/23",40:"10.10.40.1/24",
      50:"10.10.50.1/24",60:"10.10.60.1/23",70:"10.10.70.1/23",80:"10.10.80.1/24",90:"10.10.90.1/24"}
for vid, addr in gw.items():
    mkip(addr, role="anycast", desc="Gateway VLAN %d (FortiGate HA VIP)"%vid)

# Management (VLAN 80)
mkip("10.10.80.2/24", desc="FW-01 mgmt", devkey="FAF-QXD-FW-NAUS-01", ifname="loopback")
mkip("10.10.80.3/24", desc="FW-02 mgmt", devkey="FAF-QXD-FW-NAUS-02", ifname="loopback")
mkip("10.10.80.11/24", desc="Core-01 mgmt", devkey="FAF-QXD-SW-CORE-01", ifname="eth1")
mkip("10.10.80.12/24", desc="Core-02 mgmt", devkey="FAF-QXD-SW-CORE-02", ifname="eth1")
mkip("10.10.80.21/24", desc="SW-T-01 mgmt", devkey="FAF-QXD-SW-T-01", ifname="eth1")
mkip("10.10.80.22/24", desc="SW-P1-01 mgmt", devkey="FAF-QXD-SW-P1-01", ifname="eth1")
mkip("10.10.80.23/24", desc="SW-P1-02 mgmt", devkey="FAF-QXD-SW-P1-02", ifname="eth1")
mkip("10.10.80.24/24", desc="SW-P2-01 mgmt", devkey="FAF-QXD-SW-P2-01", ifname="eth1")

# APs mgmt
apip = 31
for pav, n in [("T",3),("P1",3),("P2",3)]:
    for i in range(1,n+1):
        k = "FAF-QXD-AP-%s-%02d"%(pav,i)
        mkip("10.10.80.%d/24"%apip, desc="%s mgmt"%k, devkey=k, ifname="eth0")
        apip += 1

# Servidores / NAS
mkip("10.10.80.41/24", desc="SRV-01 mgmt", devkey="FAF-QXD-SRV-01", ifname="eth0")
mkip("10.10.40.11/24", desc="SRV-01 dados (Proxmox)", devkey="FAF-QXD-SRV-01", ifname="eth1")
mkip("10.10.80.42/24", desc="SRV-02 mgmt", devkey="FAF-QXD-SRV-02", ifname="eth0")
mkip("10.10.40.12/24", desc="SRV-02 dados (Proxmox)", devkey="FAF-QXD-SRV-02", ifname="eth1")
mkip("10.10.80.51/24", desc="NAS mgmt", devkey="FAF-QXD-NAS-01", ifname="eth0")
mkip("10.10.40.51/24", desc="NAS dados", devkey="FAF-QXD-NAS-01", ifname="eth1")

# Serviços (VMs)
mkip("10.10.40.10/24", desc="DC1 - Samba AD")
mkip("10.10.40.20/24", desc="Moodle")
mkip("10.10.40.30/24", desc="Zabbix/Grafana")
mkip("10.10.40.40/24", desc="NetBox")
mkip("10.10.40.50/24", desc="Proxmox Backup Server")
mkip("10.10.50.10/24", desc="FreePBX (PABX)")
mkip("10.10.90.10/24", desc="Reverse proxy (DMZ)")

# IPs públicos de serviço (NAT entrada)
mkip("203.0.113.1/29", desc="NAT/PAT de saída")
mkip("203.0.113.2/29", desc="Reverse proxy HTTPS (Moodle+site)")
mkip("203.0.113.3/29", desc="VPN remota")
mkip("203.0.113.4/29", desc="Tronco SIP")

print("OK: IPs criados")
json.dump(IDS, open("/tmp/opencode/m4/ids_stage5.json","w"))
print("stage5 salvo")
