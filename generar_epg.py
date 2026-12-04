import csv
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

CSV_URL = "https://google.com"

req = urllib.request.urlopen(CSV_URL)
lines = [line.decode("utf-8-sig") for line in req.readlines()]
reader = csv.DictReader(lines)

tv = ET.Element("tv", {"generator-info-name": "TL+ Santa Ana EPG"})
channel = ET.SubElement(tv, "channel", {"id": "TLPlusSantaAna.sv"})
disp = ET.SubElement(channel, "display-name", {"lang": "es"})
disp.text = "TL+ Santa Ana"

html_rows = []
headers_vistos = reader.fieldnames or []

for raw_row in reader:
    row = {k.strip().lower().replace("_", " "): (v.strip() if v else "") for k, v in raw_row.items() if k}

    titulo = row.get("title")
    start_str = row.get("start xmltv")
    end_str = row.get("end xmltv")

    if not titulo or not start_str or not end_str:
        continue

    s_dt = datetime.strptime(start_str[:14], "%Y%m%d%H%M%S")
    e_dt = datetime.strptime(end_str[:14], "%Y%m%d%H%M%S")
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

    desc = row.get("desc")
    if desc:
        d = ET.SubElement(prog, "desc", {"lang": "es"})
        d.text = desc

    cat = row.get("category")
    if cat:
        c = ET.SubElement(prog, "category", {"lang": "es"})
        c.text = cat

    fecha = row.get("date") or s_dt.strftime("%Y-%m-%d")
    inicio = row.get("start time") or s_dt.strftime("%H:%M")
    fin = row.get("stop time") or e_dt.strftime("%H:%M")

    html_rows.append(
        f"<tr><td>{fecha}</td><td>{inicio} - {fin}</td>"
        f"<td>{titulo}</td><td>{desc}</td><td>{cat}</td></tr>"
    )

ET.indent(tv, space="  ")
tree = ET.ElementTree(tv)
tree.write("guide.xml", encoding="utf-8", xml_declaration=True)

aviso = ""
if not html_rows:
    aviso = f"<p><strong>Columnas detectadas en el CSV:</strong> {headers_vistos}</p>"

html_content = f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="UTF-8"><title>Guia EPG - TL+ Santa Ana</title></head>
<body>
<h1>Programacion TL+ Santa Ana (TLPlusSantaAna.sv)</h1>
{aviso}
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
