import json
from collections import Counter
from pathlib import Path
import openpyxl

workbook = Path(r"D:/Hermes ai/V&V TAHUN 2026_FORMAT BA TK PUSAT - Sumut ref.3.xlsx")
output = Path(r"D:/Hermes ai/web-kemantapan/bridge-coordinates.js")
book = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
sheet = book["DATABASE >= 2 Meter"]
headers = {str(sheet.cell(7, col).value or "").strip(): col - 1 for col in range(1, sheet.max_column + 1)}
bridge_col, lat_col, lon_col = headers["No Jembatan"], headers["Latitude"], headers["Longitude"]
coords = {}
invalid = []
duplicates = Counter()
rows = 0
for row in sheet.iter_rows(min_row=8, values_only=True):
    bridge_no, lat, lon = row[bridge_col], row[lat_col], row[lon_col]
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
