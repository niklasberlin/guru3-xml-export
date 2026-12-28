import glob
import os
import re
import subprocess
import xml.sax.saxutils as x

cmd = [
    "ldapsearch", "-x", "-LLL",
    "-H", "ldap://guru3.eventphone.de",
    "-D", "ou=40C3", "-w", "x",
    "-b", "dc=40C3,dc=eventphone,dc=de",
    "(&(sn=*)(telephoneNumber=*))",
    "sn", "telephoneNumber", "l"
]

raw = subprocess.check_output(cmd).decode("utf-8", errors="replace")
raw = re.sub(r"\r?\n ", "", raw)

entries = []
for block in raw.strip().split("\n\n"):
    sn = num = loc = ""
    for line in block.splitlines():
        if line.startswith("sn: "):
            sn = line[4:].strip()
        elif line.startswith("telephoneNumber: "):
            num = line[17:].strip()
        elif line.startswith("l: "):
            loc = line[3:].strip()
    if sn and num:
        label = f"{sn} ({loc})" if loc else sn
        entries.append((sn.lower(), label, num))

# Alphabetisch nach Name sortieren
entries.sort(key=lambda item: item[0])

# Alte XML-Teile entfernen
for old_file in glob.glob("40c3_part*.xml"):
    os.remove(old_file)

# In Pakete à 2.200 Einträge aufteilen (max. 5 Slots auf dem Yealink)
chunk_size = 2200
for idx in range(0, len(entries), chunk_size):
    part = idx // chunk_size + 1
    if part > 5:
        break
    chunk = entries[idx:idx + chunk_size]
    lines = ["<YealinkIPPhoneDirectory>"]
    for _, label, num in chunk:
        lines.append(
            f"  <DirectoryEntry><Name>{x.escape(label)}</Name>"
            f"<Telephone>{x.escape(num)}</Telephone></DirectoryEntry>"
        )
    lines.append("</YealinkIPPhoneDirectory>\n")
    with open(f"40c3_part{part}.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

print(f"{len(entries)} Eintraege verarbeitet.")

