import csv
import re
from collections import defaultdict

import sys

if len(sys.argv) < 2:
    print("Usage: python script.py <filename>")
    sys.exit(1)

filename = sys.argv[1]

with open(filename, newline='') as csvfile:
    portreader = csv.DictReader(csvfile)
    data_list = list(portreader)

portmode_access = "switchport mode access"
portmode_trunk = "switchport mode trunk"
accessport = "switchport access vlan "
trunk_allow = "switchport trunk allowed vlan only "



port_desc = {int(row["Port_ID"]): row["Description"].strip() for row in data_list}

vlan_map = defaultdict(list)
for row in data_list:
    if row["Mode"] == "Access":
        vlan = row["VLAN_ID"]
        vlan_map[vlan].append(int(row["Port_ID"]))


def compress_ranges(indexes, port_type="te", slot="0"):
    if not indexes:
        return ""
    indexes = sorted(indexes)
    ranges = []
    start = prev = indexes[0]
    for i in indexes[1:]:
        if i == prev + 1:
            prev = i
        else:
            ranges.append(f"{slot}/{start}" if start == prev else f"{slot}/{start}-{prev}")
            start = prev = i
    ranges.append(f"{slot}/{start}" if start == prev else f"{slot}/{start}-{prev}")
    return f"{port_type} " + ", ".join(ranges)


def parse_trunk_vlans(raw):
    return [v for v in re.split(r'[,\s]+', raw.strip()) if v]

with open("output.txt", "w") as f:
    f.write("Copy What's Below (Auto Generated)\n\n\n")

print("configuring access ports...")
with open("output.txt", "a") as f:
    for vlan, indexes in vlan_map.items():
        indexes_sorted = sorted(indexes)
        f.write(f"interface range {compress_ranges(indexes_sorted, port_type='te', slot='0')}\n")
        f.write(f"{portmode_access}\n")
        f.write(f"{accessport}{vlan}\n")
        f.write("exit\n\n")

        for port in indexes_sorted:
            desc = port_desc.get(port, "")
            if desc and desc.upper() != "UNUSED":
                f.write(f"interface te0/{port}\n")
                f.write(f"description {desc}\n")
                f.write("exit\n\n")

    print("configuring trunk ports...")
    for row in data_list:
        if row["Mode"] == "Trunk":
            port = row["Port_ID"]
            vlans = parse_trunk_vlans(row["VLAN_ID"])
            desc = row["Description"].strip()

            f.write(f"interface te0/{port}\n")
            if desc:
                f.write(f"description {desc}\n")
            f.write(f"{portmode_trunk}\n")
            f.write(f"{trunk_allow}{','.join(vlans)}\n")
            f.write("exit\n\n")

print("Done. Config written to output.txt")
