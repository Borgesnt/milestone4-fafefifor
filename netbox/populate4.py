import json, urllib.request, urllib.error, sys

BASE = "http://localhost:8000/api"
TOKEN = "CHANGE_ME_TOKEN"
IDS = json.load(open("/tmp/opencode/m4/ids_stage3.json"))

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

def mkif(devkey, name, typ, **kw):
    # idempotente: verifica se já existe
    existing = req("GET", "/dcim/interfaces/?device_id=%d&name=%s" % (IDS["dev_"+devkey], name))
    if existing["count"] > 0:
        IDS["if_%s_%s"%(devkey,name)] = existing["results"][0]["id"]
        return
    d = {"device": IDS["dev_"+devkey], "name": name, "type": typ}
    d.update(kw)
    x = post("/dcim/interfaces/", d)
    IDS["if_%s_%s"%(devkey,name)] = x["id"]

for fw in ["FAF-QXD-FW-NAUS-01","FAF-QXD-FW-NAUS-02"]:
    mkif(fw,"port1","1000base-t",description="WAN1 - ISP 1")
    mkif(fw,"port2","1000base-t",description="WAN2 - ISP 2")
    mkif(fw,"port3","1000base-t",description="HA link")
    mkif(fw,"port4","10gbase-x-sfpp",description="Trunk LACP para core")
    mkif(fw,"port5","1000base-t",description="DMZ")
    mkif(fw,"loopback","virtual",description="VIP HA / SVI gateways")

for sw in ["FAF-QXD-SW-CORE-01","FAF-QXD-SW-CORE-02"]:
    for i in range(1,49):
        mkif(sw,"eth%d"%i,"1000base-t")
    mkif(sw,"uplink1","10gbase-x-sfpp",description="Uplink 10G")
    mkif(sw,"uplink2","10gbase-x-sfpp",description="Uplink 10G")

for sw in ["FAF-QXD-SW-T-01","FAF-QXD-SW-P1-01","FAF-QXD-SW-P1-02","FAF-QXD-SW-P2-01"]:
    for i in range(1,49):
        mkif(sw,"eth%d"%i,"1000base-t",description="PoE")
    mkif(sw,"uplink1","10gbase-x-sfpp",description="Uplink 10G")
    mkif(sw,"uplink2","10gbase-x-sfpp",description="Uplink 10G")

for pav, n in [("T",3),("P1",3),("P2",3)]:
    for i in range(1,n+1):
        k = "FAF-QXD-AP-%s-%02d"%(pav,i)
        mkif(k,"eth0","1000base-t",description="Uplink PoE")
        mkif(k,"wlan0","ieee802.11ax",description="2.4GHz")
        mkif(k,"wlan1","ieee802.11ax",description="5GHz")

for srv in ["FAF-QXD-SRV-01","FAF-QXD-SRV-02"]:
    mkif(srv,"eth0","1000base-t",description="MGMT")
    mkif(srv,"eth1","10gbase-t",description="Dados/VMs")
mkif("FAF-QXD-NAS-01","eth0","1000base-t",description="MGMT")
mkif("FAF-QXD-NAS-01","eth1","10gbase-t",description="Dados/backup 10G")

print("OK: interfaces criadas (idempotente)")
json.dump(IDS, open("/tmp/opencode/m4/ids_stage4.json","w"))
print("stage4 salvo")
