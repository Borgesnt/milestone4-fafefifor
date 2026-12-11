import json, urllib.request, urllib.error, sys

BASE = "http://localhost:8000/api"
TOKEN = "CHANGE_ME_TOKEN"
IDS = json.load(open("/tmp/opencode/m4/ids_stage1.json"))

def req(method, path, data=None):
    url = BASE + path
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(url, data=body, method=method)
    r.add_header("Authorization", "Token " + TOKEN)
    r.add_header("Content-Type", "application/json")
    r.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(r) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("ERRO", method, path, e.code, e.read().decode()[:400]); sys.exit(1)

def post(p,d): return req("POST",p,d)

# ---- VLANs ----
vlans = [(10,"ADMIN"),(20,"DOCENTES"),(30,"LAB-ALUNOS"),(40,"SERVIDORES"),
         (50,"VOIP"),(60,"WIFI-INST"),(70,"WIFI-GUEST"),(80,"MGMT"),(90,"DMZ")]
for vid, name in vlans:
    v = post("/ipam/vlans/", {"vid":vid,"name":name,"site":IDS["site_faf-qxd"],"status":"active"})
    IDS["vlan_%d"%vid] = v["id"]

# ---- Prefixes ----
site_qxd = IDS["site_faf-qxd"]
site_fil = IDS["site_faf-fil"]
prefixes = [
    ("10.10.0.0/16", site_qxd, None, "Bloco agregado da matriz"),
    ("10.20.0.0/16", site_fil, None, "Bloco agregado da filial (reservado)"),
    ("10.10.10.0/24", site_qxd, 10, "ADMIN"),
    ("10.10.20.0/24", site_qxd, 20, "DOCENTES"),
    ("10.10.30.0/23", site_qxd, 30, "LAB-ALUNOS"),
    ("10.10.40.0/24", site_qxd, 40, "SERVIDORES"),
    ("10.10.50.0/24", site_qxd, 50, "VOIP"),
    ("10.10.60.0/23", site_qxd, 60, "WIFI-INST"),
    ("10.10.70.0/23", site_qxd, 70, "WIFI-GUEST"),
    ("10.10.80.0/24", site_qxd, 80, "MGMT"),
    ("10.10.90.0/24", site_qxd, 90, "DMZ"),
    ("192.0.2.0/30", site_qxd, None, "WAN1 - ISP 1 (RFC 5737 exemplo)"),
    ("198.51.100.0/30", site_qxd, None, "WAN2 - ISP 2 (RFC 5737 exemplo)"),
    ("203.0.113.0/29", site_qxd, None, "Serviços publicados/NAT (RFC 5737 exemplo)"),
]
for pfx, site, vlan, desc in prefixes:
    d = {"prefix":pfx,"site":site,"status":"active","description":desc}
    if vlan: d["vlan"] = IDS["vlan_%d"%vlan]
    x = post("/ipam/prefixes/", d)
    IDS["pfx_"+pfx] = x["id"]

print("OK: VLANs e prefixos")
json.dump(IDS, open("/tmp/opencode/m4/ids_stage2.json","w"))
print("stage2 salvo")
