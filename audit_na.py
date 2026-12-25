import openpyxl, os, datetime
p = r"D:/Hermes ai/Stripmap 2026 master 211226.xlsx"
print("modified", datetime.datetime.fromtimestamp(os.path.getmtime(p)).isoformat())
w = openpyxl.load_workbook(p, read_only=True, data_only=True)
for name, first in [("SMD Sem 1 26", 4), ("SMD sem 2 26", 5), ("IRI SEM 1 26 N", 2), ("IRI SEM 2 26", 2), ("PCI 2026 100", 2)]:
    s = w[name]
    bad = []
    route_count = 0
    for row in s.iter_rows(min_row=first, values_only=True):
        if row[0] and str(row[0]).strip().upper() not in {"TOTAL_LINKID", "TOTAL_NAMA_RUAS"} and isinstance(row[3], (int, float)) and not isinstance(row[3], bool):
            route_count += 1
            for i, v in enumerate(row):
                if isinstance(v, str) and v.strip().upper() in {"#N/A", "N/A"}:
                    bad.append((str(row[0]), i+1, v))
    print(name, "routes", route_count, "n/a cells", len(bad), "examples", bad[:30])
