import openpyxl
from collections import Counter
p = r"D:/Hermes ai/V&V TAHUN 2026_FORMAT BA TK PUSAT - link.xlsx"
w = openpyxl.load_workbook(p, read_only=True, data_only=True)
s = w["DATABASE >= 2 Meter"]
for rn, row in enumerate(s.iter_rows(min_row=1, max_row=15, min_col=1, max_col=65, values_only=True), 1):
    print("ROW", rn, [(i+1, v) for i, v in enumerate(row) if v is not None])
for rn, row in enumerate(s.iter_rows(min_row=7, max_row=20, min_col=65, max_col=66, values_only=True), 7):
    print("COORD", rn, row)
coords = list(s.iter_rows(min_row=8, max_row=s.max_row, min_col=65, max_col=66, values_only=True))
print("coordinate rows", len(coords), "nonempty pairs", sum(a is not None and b is not None for a,b in coords))
print("coordinate sample", [(i+8,a,b) for i,(a,b) in enumerate(coords) if a is not None and b is not None][:8])
print("coordinate bounds", min((a for a,b in coords if isinstance(a,(int,float))),default=None), max((a for a,b in coords if isinstance(a,(int,float))),default=None), min((b for a,b in coords if isinstance(b,(int,float))),default=None), max((b for a,b in coords if isinstance(b,(int,float))),default=None))

