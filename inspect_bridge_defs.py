import openpyxl
p = r"D:/Hermes ai/V&V TAHUN 2026_FORMAT BA TK PUSAT - link.xlsx"
w = openpyxl.load_workbook(p, read_only=True, data_only=True)
for name in ["data paparan", "A.4 NILAI KONDISI", "A.2 REKAPITULASI"]:
    s=w[name]
    print("SHEET",name,s.max_row,s.max_column)
    for rn,row in enumerate(s.iter_rows(min_row=1,max_row=min(s.max_row,25),values_only=True),1):
        vals=[(i+1,v) for i,v in enumerate(row) if v is not None]
        if vals: print(rn,vals)
