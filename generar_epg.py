import csv
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

CSV_URL = "https://docs.google.com/spreadsheets/d/1ilgLVOGbNTCyg8yPtaA5wOUCtIuBlaFlCuVth4JeiyM/export?format=csv&gid=0"

req_obj = urllib.request.Request(CSV_URL, headers={"User-Agent": "Mozilla/5.0"})
req = urllib.request.urlopen(req_obj)
lines = [line.decode("utf-8-sig") for line in req.readlines()]
reader = csv.reader(lines)

tv = ET.Element("tv", {"generator-info-name": "TL+ Santa Ana EPG"})
channel = ET.SubElement(tv, "channel", {"id": "TLPlusSantaAna.sv"})
disp = ET.SubElement(channel, "display-name", {"lang": "es"})
disp.text = "TL+ Santa Ana"

html_rows = []
filas = list(reader)

for idx, cols in enumerate(filas):
    if idx == 0 or len(cols) < 10:
        continue

    fecha = cols[2].strip()
    inicio = cols[3].strip()
    fin = cols[4].strip()
    titulo = cols[5].strip()
    desc = cols[6].strip()
    cat = cols[7].strip()
    start_str = cols[8].strip()
    end_str = cols[9].strip()

    if not titulo or len(start_str) < 14 or len(end_str) < 14:
        continue

    try:
        s_dt = datetime.strptime(start_str[:14], "%Y%m%d%H%M%S")
        e_dt = datetime.strptime(end_str[:14], "%Y%m%d%H%M%S")
    except ValueError:
        continue

    if e_dt <= s_dt:
        e_dt += timedelta(days=1)
        end_str = e_dt.strftime("%Y%m%d%H%M%S") + start_str[14:]

    prog = ET.SubElement(tv, "programme", {
        "start": start_str,
        "stop": end_str,
        "channel": "TLPlusSantaAna.sv"
    })
    t = ET.SubElement(prog, "title", {"lang": "es"})
    t.text = titulo

    if desc:
        d = ET.SubElement(prog, "desc", {"lang": "es"})
        d.text = desc

    if cat:
        c = ET.SubElement(prog, "category", {"lang": "es"})
        c.text = cat

    html_rows.append(
        f"<tr><td>{fecha}</td><td>{inicio} - {fin}</td>"
        f"<td>{titulo}</td><td>{desc}</td><td>{cat}</td></tr>"
    )

ET.indent(tv, space="  ")
tree = ET.ElementTree(tv)
tree.write("guide.xml", encoding="utf-8", xml_declaration=True)

html_content = f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><title>Guia EPG - TL+ Santa Ana</title></head>
<body>
<h1>Programacion TL+ Santa Ana (TLPlusSantaAna.sv)</h1>
<table border="1">
<thead><tr><th>Fecha</th><th>Horario</th><th>Programa</th><th>Descripcion</th><th>Categoria</th></tr></thead>
<tbody>
{"".join(html_rows)}
</tbody>
</table>
</body>
</html>"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html_content)
