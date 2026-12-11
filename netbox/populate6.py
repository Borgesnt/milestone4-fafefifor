import json, urllib.request, urllib.error, sys

BASE = "http://localhost:8000/api"
TOKEN = "CHANGE_ME_TOKEN"
IDS = json.load(open("/tmp/opencode/m4/ids_stage5.json"))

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

def term(dev, ifn):
    return {"object_type":"dcim.interface","object_id": IDS["if_%s_%s"%(dev,ifn)]}

def cable(a, b, ctype="mmf-om4", label=""):
    d = {"a_terminations":[term(*a)], "b_terminations":[term(*b)], "status":"connected", "type":ctype}
    if label: d["label"] = label
    post("/dcim/cables/", d)

# Backbone FW <-> Core (fibra)
cable(("FAF-QXD-FW-NAUS-01","port4"),("FAF-QXD-SW-CORE-01","uplink1"), label="FW-A <-> Core-01")
cable(("FAF-QXD-FW-NAUS-02","port4"),("FAF-QXD-SW-CORE-02","uplink1"), label="FW-B <-> Core-02")
# Intercore
cable(("FAF-QXD-SW-CORE-01","uplink2"),("FAF-QXD-SW-CORE-02","uplink2"), label="Core-01 <-> Core-02")

# Core <-> acesso (fibra 10G)
access = [("FAF-QXD-SW-T-01","eth2"),("FAF-QXD-SW-P1-01","eth3"),
          ("FAF-QXD-SW-P1-02","eth4"),("FAF-QXD-SW-P2-01","eth5")]
for sw, coreport in access:
    cable(("FAF-QXD-SW-CORE-01",coreport),(sw,"uplink1"), label="Core-01 <-> %s"%sw)
    cable(("FAF-QXD-SW-CORE-02",coreport),(sw,"uplink2"), label="Core-02 <-> %s"%sw)

# Servidores / NAS (Cat6/DAC 10G)
cable(("FAF-QXD-SW-CORE-01","eth6"),("FAF-QXD-SRV-01","eth1"), ctype="cat6", label="Core-01 <-> SRV-01")
cable(("FAF-QXD-SW-CORE-02","eth6"),("FAF-QXD-SRV-02","eth1"), ctype="cat6", label="Core-02 <-> SRV-02")
cable(("FAF-QXD-SW-CORE-01","eth7"),("FAF-QXD-NAS-01","eth1"), ctype="cat6", label="Core-01 <-> NAS")

# APs <-> acesso (Cat6 PoE)
ap_map = [("T","FAF-QXD-SW-T-01"),("P1","FAF-QXD-SW-P1-01"),("P1","FAF-QXD-SW-P1-02"),("P2","FAF-QXD-SW-P2-01")]
# T: 3 APs no SW-T-01; P1: 3 APs distribuidos; P2: 3 APs
p1_split = [("AP-P1-01","FAF-QXD-SW-P1-01"),("AP-P1-02","FAF-QXD-SW-P1-01"),("AP-P1-03","FAF-QXD-SW-P1-02")]
pairs = []
for i in range(1,4): pairs.append(("FAF-QXD-AP-T-%02d"%i, "FAF-QXD-SW-T-01"))
for i in range(1,4): pairs.append(("FAF-QXD-AP-P1-%02d"%i, "FAF-QXD-SW-P1-01" if i<=2 else "FAF-QXD-SW-P1-02"))
for i in range(1,4): pairs.append(("FAF-QXD-AP-P2-%02d"%i, "FAF-QXD-SW-P2-01"))
port = 10
for ap, sw in pairs:
    cable((sw,"eth%d"%port),(ap,"eth0"), ctype="cat6", label="%s <-> %s"%(sw,ap))
    port += 1

print("OK: cabos criados")
