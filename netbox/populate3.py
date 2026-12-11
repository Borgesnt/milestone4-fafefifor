import json, urllib.request, urllib.error, sys

BASE = "http://localhost:8000/api"
TOKEN = "CHANGE_ME_TOKEN"
IDS = json.load(open("/tmp/opencode/m4/ids_stage2.json"))

def req(method, path, data=None):
    url = BASE + path
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(url, data=body, method=method)
    r.add_header("Authorization", "Token " + TOKEN)
    r.add_header("Content-Type", "application/json"); r.add_header("Accept","application/json")
    try:
        with urllib.request.urlopen(r) as resp: return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("ERRO", method, path, e.code, e.read().decode()[:400]); sys.exit(1)

def post(p,d): return req("POST",p,d)

site = IDS["site_faf-qxd"]
rack = IDS["rack"]
loc = {k:IDS[k] for k in IDS if k.startswith("loc_")}

# ---- Devices ----
def mkdev(name, dt, role, location=None, rack_pos=None, status="active", desc=""):
    d = {"name":name,"device_type":IDS["dt_"+dt],"role":IDS["role_"+role],
         "site":site,"status":status,"description":desc}
    if location: d["location"] = loc["loc_"+location]
    if rack_pos:
        d["rack"] = rack; d["position"] = rack_pos; d["face"] = "front"
    x = post("/dcim/devices/", d)
    IDS["dev_"+name] = x["id"]
    return x["id"]

# Core / firewall / servidores no rack NAUS
mkdev("FAF-QXD-FW-NAUS-01","fortigate-70g","firewall",location="NAUS",rack_pos=42,desc="FortiGate HA ativo")
mkdev("FAF-QXD-FW-NAUS-02","fortigate-70g","firewall",location="NAUS",rack_pos=41,desc="FortiGate HA passivo")
mkdev("FAF-QXD-SW-CORE-01","usw-pro-max-48","distribution-switch",location="NAUS",rack_pos=40,desc="Core/distribuição")
mkdev("FAF-QXD-SW-CORE-02","usw-pro-max-48","distribution-switch",location="NAUS",rack_pos=39,desc="Core/distribuição")
mkdev("FAF-QXD-SRV-01","poweredge-t360","server",location="NAUS",rack_pos=38,desc="Cluster Proxmox nó 1")
mkdev("FAF-QXD-SRV-02","poweredge-t360","server",location="NAUS",rack_pos=37,desc="Cluster Proxmox nó 2")
mkdev("FAF-QXD-NAS-01","ds923plus","nas",location="NAUS",rack_pos=36,desc="NAS Synology DS923+")

# Switches de acesso
mkdev("FAF-QXD-SW-T-01","usw-pro-max-48-poe","access-switch",location="T",desc="Acesso térreo")
mkdev("FAF-QXD-SW-P1-01","usw-pro-max-48-poe","access-switch",location="P1",desc="Acesso 1º pav - lab")
mkdev("FAF-QXD-SW-P1-02","usw-pro-max-48-poe","access-switch",location="P1",desc="Acesso 1º pav - lab")
mkdev("FAF-QXD-SW-P2-01","usw-pro-max-48-poe","access-switch",location="P2",desc="Acesso 2º pav")

# APs (9)
for pav, n in [("T",3),("P1",3),("P2",3)]:
    for i in range(1,n+1):
        mkdev("FAF-QXD-AP-%s-%02d"%(pav,i),"u6-plus","access-point",location=pav,desc="AP Wi-Fi 6")

print("OK: devices criados")
json.dump(IDS, open("/tmp/opencode/m4/ids_stage3.json","w"))
print("stage3 salvo")
