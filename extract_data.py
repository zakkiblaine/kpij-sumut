import json
import openpyxl

source = r"D:/Hermes ai/Stripmap 2026 master 211226.xlsx"
out = r"D:/Hermes ai/web-kemantapan/data.js"
w = openpyxl.load_workbook(source, read_only=True, data_only=True)
def number(value):
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else 0

def read_routes(sheet_name, first_row):
    routes = []
    for row in w[sheet_name].iter_rows(min_row=first_row, values_only=True):
        if row[0] and str(row[0]).strip().upper() not in {"TOTAL_LINKID", "TOTAL_NAMA_RUAS"} and isinstance(row[3], (int, float)) and not isinstance(row[3], bool):
            route_id = str(row[0]).strip()
            mantap_pct = number(row[37])
            no_mantap = number(row[38]) if sheet_name == "SMD sem 2 26" else number(row[32]) + number(row[34])
            no_mantap_pct = number(row[39]) if sheet_name == "SMD sem 2 26" else 100 - mantap_pct
            routes.append({
                "id": route_id, "name": str(row[1] or ""),
                "lintas": str(row[2] or ""),
                "length": number(row[3]), "baik": number(row[28]), "sedang": number(row[30]),
                "rr": number(row[32]), "rb": number(row[34]), "mantap": number(row[36]),
                "mantapPct": mantap_pct, "tidakMantap": no_mantap,
                "tidakPct": no_mantap_pct,
                "iri": row[40] if len(row) > 40 and isinstance(row[40], (int, float)) else None
            })
    return routes

datasets = {"sem1": read_routes("SMD Sem 1 26", 4), "sem2": read_routes("SMD sem 2 26", 5)}

# PJN/PPK are route attributes in the road workbook, not bridge attributes.
# SUMUT LINK 2022 stores the current road mapping in columns AC:AG.
road_admin = {}
admin_sheet = w["SUMUT LINK 2022"]
for row in admin_sheet.iter_rows(values_only=True):
    link = str(row[28] or "").strip() if len(row) > 28 else ""
    pjn = str(row[31] or "").strip() if len(row) > 31 else ""
    ppk = str(row[32] or "").strip() if len(row) > 32 else ""
    if link and pjn and ppk and link.upper() not in {"TOTAL_LINKID", "TOTAL_NAMA_RUAS"}:
        road_admin[link] = {"pjn": pjn, "ppk": ppk}

# 03092A is a newer road link missing from the older road-admin block.
# User confirmed it belongs with adjacent PPK 2.6 / PJN II.
road_admin["03092A"] = {"pjn": "PJN II", "ppk": "PPK 2.6"}

route_id = "03002"
segments_by_key = {}
for sheet_name, target_field in [("IRI SEM 2 26", "iri"), ("PCI 2026 100", "pci")]:
    sheet = w[sheet_name]
    headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True))
    ix = {str(value).strip().lower(): i for i, value in enumerate(headers) if value is not None}
    id_col = ix.get("linkid")
    start_col = ix.get("sta_from", ix.get("from_sta"))
    end_col = ix.get("sta_to", ix.get("to_sta"))
    lane_col = ix.get("lane_code")
    metric_col = ix.get("iri s2", ix.get("iri")) if target_field == "iri" else ix.get("pci")
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if id_col is None or str(row[id_col]) != route_id:
            continue
        start, end, lane = row[start_col], row[end_col], str(row[lane_col] or "")
        key = (start, end, lane)
        record = segments_by_key.setdefault(key, {"from": start, "to": end, "lane": lane})
        record[target_field] = row[metric_col] if metric_col is not None else None
segments = sorted(segments_by_key.values(), key=lambda item: (item["from"] or 0, item["lane"]))

bridge_path = r"D:/Hermes ai/V&V TAHUN 2026_FORMAT BA TK PUSAT - link.xlsx"
bridge_wb = openpyxl.load_workbook(bridge_path, read_only=True, data_only=True)
bridge_sheet = bridge_wb["DATABASE >= 2 Meter"]
nk_groups = {nk: {"nk": nk, "count": 0, "length": 0.0} for nk in range(6)}
bridge_records = []
for row in bridge_sheet.iter_rows(min_row=8, values_only=True):
    bridge_id = row[1] if len(row) > 1 else None
    length = row[25] if len(row) > 25 else None
    nk = row[58] if len(row) > 58 else None  # Excel column BG
    if not bridge_id or not isinstance(nk, (int, float)) or isinstance(nk, bool) or int(nk) != nk or int(nk) not in nk_groups:
        continue
    nk = int(nk)
    nk_groups[nk]["count"] += 1
    nk_groups[nk]["length"] += number(length)
    bridge_records.append({"link": str(row[4]).strip(), "roadName": str(row[5] or "").strip(), "no": row[7], "name": str(row[12] or "").strip(), "pjn": str(row[22] or "").strip(), "ppk": str(row[23] or "").strip(), "length": number(length), "width": number(row[30] if len(row)>30 else None), "type": str(row[42] or "").strip(), "year": row[45], "nk": nk})
nk_values = [nk_groups[nk] for nk in range(6)]
mantap_count = sum(nk_groups[nk]["count"] for nk in (0, 1, 2))
not_mantap_count = sum(nk_groups[nk]["count"] for nk in (3, 4, 5))
bridge_summary = {
    "source": "V&V TAHUN 2026_FORMAT BA TK PUSAT - link.xlsx · DATABASE >= 2 Meter · BG",
    "total": sum(group["count"] for group in nk_values),
    "totalLength": sum(group["length"] for group in nk_values),
    "mantap": mantap_count,
    "mantapLength": sum(nk_groups[nk]["length"] for nk in (0, 1, 2)),
    "notMantap": not_mantap_count,
    "notMantapLength": sum(nk_groups[nk]["length"] for nk in (3, 4, 5)),
    "nk": nk_values,
}
with open(out, "w", encoding="utf-8") as file:
    file.write("window.ROAD_DATA = ")
    json.dump({"datasets": datasets, "routeAdmin": road_admin, "segments": segments, "bridgeSummary": bridge_summary, "bridges": bridge_records}, file, ensure_ascii=False, separators=(",", ":"))
    file.write(";\n")
print(f"sem1={len(datasets['sem1'])} sem2={len(datasets['sem2'])} segments={len(segments)} bridges={bridge_summary['total']} mantap={mantap_count} not_mantap={not_mantap_count} output={out}")
