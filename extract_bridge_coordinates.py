import json
from collections import Counter
from pathlib import Path
import openpyxl

workbook = Path(r"D:/Hermes ai/V&V TAHUN 2026_FORMAT BA TK PUSAT - link.xlsx")
output = Path(r"D:/Hermes ai/web-kemantapan/bridge-coordinates.js")
book = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
sheet = book["DATABASE >= 2 Meter"]
headers = [sheet.cell(7, col).value for col in range(1, 67)]
assert headers[7] == "No Jembatan" and headers[64] == "Latitude" and headers[65] == "Longitude", (headers[7], headers[64:66])
coords = {}
invalid = []
duplicates = Counter()
rows = 0
for row in sheet.iter_rows(min_row=8, min_col=1, max_col=66, values_only=True):
    bridge_no, lat, lon = row[7], row[64], row[65]
    if not bridge_no:
        continue
    rows += 1
    if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
        invalid.append(str(bridge_no))
        continue
    key = str(bridge_no).strip()
    duplicates[key] += 1
    if key not in coords:
        coords[key] = {"lat": float(lat), "lon": float(lon), "sourceRow": rows + 7}
output.write_text("window.BRIDGE_COORDS = " + json.dumps(coords, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print(json.dumps({"output": str(output), "workbook_data_rows": rows, "unique_coordinate_ids": len(coords), "duplicate_ids": {k:v for k,v in duplicates.items() if v > 1}, "missing_or_invalid_coordinates": len(invalid), "missing_sample": invalid[:20], "sample": list(coords.items())[:3]}, ensure_ascii=False))
