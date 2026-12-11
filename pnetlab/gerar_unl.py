# LAB COMPLETO FAFEFIFOR (M3): dual-stack IPv4/IPv6, 9 VLANs, HA firewall,
# 2 core + 4 acesso (OVS), 2 servidores + NAS, 8 PCs de lab, filial com VPN.
# Switches L2 = nós docker com Open vSwitch (trunk/access 802.1Q).

LAB_ATTRS = ('name="fafefifor-m4" version="1" scripttimeout="300" password="" author="1" '
             'countdown="60" darkmode="" mode3d="" nogrid="1" joinable="2" joinable_emails="" '
             'openable="2" openable_emails="" editable="2" editable_emails="" multi_config_active=""')

def docker_node(nid, name, image, icon, left, top, ethernet, ram="256"):
    console_2nd = "rdp" if "linux-desktop" in image else ""
    attrs = (f'id="{nid}" type="docker" template="docker" config="0" config_script="config_docker.py" '
             f'script_timeout="" config_data="" multi_config="W10=" delay="0" icon="{icon}" '
             f'image="{image}" left="{left}" name="{name}" top="{top}" size="0" console="telnet" '
             f'ethernet="{ethernet}" nvram="1024" ram="{ram}" serial="0" idlepc="0x0" cpu="1" '
             f'cpulimit="1" docker_options="--privileged" username="" password="" console_2nd="{console_2nd}" '
             f'map_port="" map_port_2nd="" eth1_dhcp="0" eth1_ip="" eth2_dhcp="0" eth2_ip="" '
             f'eth3_dhcp="0" eth3_ip="" eth4_dhcp="0" eth4_ip="" eth5_dhcp="0" eth5_ip="" '
             f'eth6_dhcp="0" eth6_ip="" eth7_dhcp="0" eth7_ip="" eth8_dhcp="0" eth8_ip="" '
             f'default_route="" DNS=""')
    return attrs

nodes = []   # (name, nodeattr)
links = {}   # node -> [(net_id, if_id, if_name)]
nets = []    # (net_id, name)

def N(name, nodeattr): nodes.append((name, nodeattr))
def L(net_id, node, if_id, if_name): links.setdefault(node, []).append((net_id, if_id, if_name))
def NET(nid, name): nets.append((nid, name))

# ---- Redes ----
NET(1, "WAN")
NET(2, "TRUNK-M")      # FW -> 2 core
NET(3, "TRUNK-T")      # core1 -> SW-T
NET(4, "TRUNK-P1a")    # core1 -> SW-P1-01
NET(5, "TRUNK-P1b")    # core1 -> SW-P1-02
NET(6, "TRUNK-P2")     # core2 -> SW-P2-01
NET(7, "VLAN10-ADMIN")
NET(8, "VLAN20-DOCENTES")
NET(9, "VLAN30-LAB-A") # labs 1 e 2 (PCs 01-04)
NET(10, "VLAN30-LAB-B")# labs 3 e 4 (PCs 05-08)
NET(11, "VLAN40-SRV")
NET(12, "VLAN50-VOIP")
NET(13, "VLAN60-WIFI")
NET(14, "VLAN70-GUEST")
NET(15, "FIL-TRUNK")
NET(16, "FIL-LAN")

# ---- Matriz ----
N("ISP", docker_node(1, "ISP", "pnetlab/ubuntu_sv:latest", "Server.png", 60, 80, 2))
L(1, "ISP", 1, "eth1")

# FW-01 (HA ativo): eth1=WAN, eth2=trunk para os core
N("FW-01", docker_node(2, "FW-01", "pnetlab/ubuntu_sv:latest", "Firewall.png", 240, 300, 3, "512"))
L(1, "FW-01", 1, "eth1")
L(2, "FW-01", 2, "eth2")
# FW-02 (HA standby)
N("FW-02", docker_node(3, "FW-02", "pnetlab/ubuntu_sv:latest", "Firewall.png", 60, 300, 2, "512"))
L(1, "FW-02", 1, "eth1")

# Core switches (OVS)
N("SW-CORE-01", docker_node(4, "SW-CORE-01", "pnetlab/ubuntu_sv:latest", "L3Switch Blue.png", 240, 460, 7))
L(2, "SW-CORE-01", 1, "eth1")
L(3, "SW-CORE-01", 2, "eth2")
L(4, "SW-CORE-01", 3, "eth3")
L(5, "SW-CORE-01", 4, "eth4")
L(11, "SW-CORE-01", 5, "eth5")
L(13, "SW-CORE-01", 6, "eth6")
N("SW-CORE-02", docker_node(5, "SW-CORE-02", "pnetlab/ubuntu_sv:latest", "L3Switch Blue.png", 240, 620, 3))
L(2, "SW-CORE-02", 1, "eth1")
L(6, "SW-CORE-02", 2, "eth2")

# Access switches (OVS)
N("SW-T-01", docker_node(6, "SW-T-01", "pnetlab/ubuntu_sv:latest", "Switch Blue.png", 460, 380, 4))
L(3, "SW-T-01", 1, "eth1")
L(7, "SW-T-01", 2, "eth2")
L(8, "SW-T-01", 3, "eth3")
N("SW-P1-01", docker_node(7, "SW-P1-01", "pnetlab/ubuntu_sv:latest", "Switch Blue.png", 460, 520, 3))
L(4, "SW-P1-01", 1, "eth1")
L(9, "SW-P1-01", 2, "eth2")
N("SW-P1-02", docker_node(8, "SW-P1-02", "pnetlab/ubuntu_sv:latest", "Switch Blue.png", 460, 660, 3))
L(5, "SW-P1-02", 1, "eth1")
L(10, "SW-P1-02", 2, "eth2")
N("SW-P2-01", docker_node(9, "SW-P2-01", "pnetlab/ubuntu_sv:latest", "Switch Blue.png", 460, 800, 4))
L(6, "SW-P2-01", 1, "eth1")
L(12, "SW-P2-01", 2, "eth2")
L(14, "SW-P2-01", 3, "eth3")

# Servidores + NAS (VLAN 40)
N("SRV-01", docker_node(10, "SRV-01", "pnetlab/ubuntu_sv:latest", "Server.png", 700, 420, 2))
L(11, "SRV-01", 1, "eth1")
N("SRV-02", docker_node(11, "SRV-02", "pnetlab/ubuntu_sv:latest", "Server.png", 700, 500, 2))
L(11, "SRV-02", 1, "eth1")
N("NAS", docker_node(12, "NAS", "pnetlab/ubuntu_sv:latest", "Server.png", 700, 580, 2))
L(11, "NAS", 1, "eth1")

# 8 PCs de laboratório (representando 80; 2 por lab)
lab_net = {1:9, 2:9, 3:9, 4:9, 5:10, 6:10, 7:10, 8:10}
for i in range(1, 9):
    name = "LAB-%02d" % i
    N(name, docker_node(12+i, name, "pnetlab/linux-desktop:latest", "Desktop.png", 700, 660 + (i-1)*36, 2))
    L(lab_net[i], name, 1, "eth1")

# Outros clientes
N("ADMIN", docker_node(21, "ADMIN", "pnetlab/linux-desktop:latest", "Desktop.png", 700, 60, 2)); L(7, "ADMIN", 1, "eth1")
N("DOCENTE", docker_node(22, "DOCENTE", "pnetlab/linux-desktop:latest", "Desktop.png", 700, 120, 2)); L(8, "DOCENTE", 1, "eth1")
N("VOZ", docker_node(23, "VOZ", "pnetlab/linux-desktop:latest", "Desktop.png", 900, 800, 2)); L(12, "VOZ", 1, "eth1")
N("GUEST", docker_node(24, "GUEST", "pnetlab/linux-desktop:latest", "Desktop.png", 900, 860, 2)); L(14, "GUEST", 1, "eth1")
N("AP-01", docker_node(25, "AP-01", "pnetlab/ubuntu_sv:latest", "Server.png", 900, 680, 2)); L(13, "AP-01", 1, "eth1")

# ---- Filial ----
N("FW-FIL", docker_node(26, "FW-FIL", "pnetlab/ubuntu_sv:latest", "Firewall.png", 240, 900, 3, "512"))
L(1, "FW-FIL", 1, "eth1")
L(15, "FW-FIL", 2, "eth2")
N("SW-FIL", docker_node(27, "SW-FIL", "pnetlab/ubuntu_sv:latest", "Switch Blue.png", 460, 940, 3))
L(15, "SW-FIL", 1, "eth1")
L(16, "SW-FIL", 2, "eth2")
N("FIL-PC", docker_node(28, "FIL-PC", "pnetlab/linux-desktop:latest", "Desktop.png", 700, 940, 2))
L(16, "FIL-PC", 1, "eth1")

# ---- Gerar XML ----
out = []
out.append('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>')
out.append(f'<lab {LAB_ATTRS}>')
out.append('  <topology><nodes>')
for name, attr in nodes:
    out.append(f'      <node {attr}>')
    for net_id, if_id, if_name in links[name]:
        out.append(f'        <interface id="{if_id}" name="{if_name}" type="ethernet" network_id="{net_id}" style="" linkstyle="" color="" label="" linkcfg="" labelpos="" srcpos="" dstpos="" width="" fontsize=""/>')
    out.append('      </node>')
out.append('    </nodes><networks>')
for nid, name in nets:
    out.append(f'      <network id="{nid}" type="bridge" name="{name}" left="0" top="0" visibility="0" icon="cloud.png" size=""/>')
out.append('    </networks></topology>')
out.append('  <objects><textobjects></textobjects></objects>')
out.append('</lab>')

open('fafefifor-m4.unl', 'w').write('\n'.join(out))
print("GERADO:", len(nodes), "nós,", len(nets), "redes")
