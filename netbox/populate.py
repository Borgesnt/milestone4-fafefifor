import json, urllib.request, urllib.error, sys

BASE = "http://localhost:8000/api"
TOKEN = "CHANGE_ME_TOKEN"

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
        print("ERRO", method, path, e.code, e.read().decode()[:400])
        sys.exit(1)

def post(path, data):
    return req("POST", path, data)

def get(path):
    return req("GET", path)

IDS = {}

# ---- Sites ----
for name, slug, desc in [("FAF-QXD","faf-qxd","Matriz - Quixadá"),
                          ("FAF-FIL","faf-fil","Filial (a confirmar)")]:
    s = post("/dcim/sites/", {"name":name,"slug":slug,"status":"active","description":desc})
    IDS["site_"+slug] = s["id"]

# ---- Locations ----
for loc in ["NAUS","T","P1","P2"]:
    l = post("/dcim/locations/", {"name":loc,"slug":loc.lower(),"site":IDS["site_faf-qxd"],"status":"active"})
    IDS["loc_"+loc] = l["id"]

# ---- Racks ----
r = post("/dcim/racks/", {"name":"RACK-NAUS-01","site":IDS["site_faf-qxd"],
    "location":IDS["loc_NAUS"],"status":"active","u_height":42,"width":19,"outer_unit":"mm"})
IDS["rack"] = r["id"]

# ---- Manufacturers ----
for m in ["Fortinet","Ubiquiti","Dell","Synology","APC","Yealink"]:
    x = post("/dcim/manufacturers/", {"name":m,"slug":m.lower()})
    IDS["mfr_"+m.lower()] = x["id"]

# ---- Device Types ----
dtypes = [("FortiGate 70G","fortigate-70g","Fortinet"),
          ("USW-Pro-Max-48","usw-pro-max-48","Ubiquiti"),
          ("USW-Pro-Max-48-PoE","usw-pro-max-48-poe","Ubiquiti"),
          ("U6+","u6-plus","Ubiquiti"),
          ("PowerEdge T360","poweredge-t360","Dell"),
          ("DS923+","ds923plus","Synology")]
for name, slug, mfr in dtypes:
    x = post("/dcim/device-types/", {"model":name,"slug":slug,"manufacturer":IDS["mfr_"+mfr.lower()]})
    IDS["dt_"+slug] = x["id"]

# ---- Device Roles ----
roles = [("Firewall","firewall"),("Distribution Switch","distribution-switch"),
         ("Access Switch","access-switch"),("Access Point","access-point"),
         ("Server","server"),("NAS","nas")]
for name, slug in roles:
    x = post("/dcim/device-roles/", {"name":name,"slug":slug,"color":"607d8b"})
    IDS["role_"+slug] = x["id"]

print("OK: sites, locations, rack, manufacturers, types, roles")
json.dump(IDS, open("/tmp/opencode/m4/ids_stage1.json","w"))
print("stage1 salvo")
