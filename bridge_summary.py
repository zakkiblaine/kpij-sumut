import openpyxl
from collections import Counter, defaultdict
p = r"D:/Hermes ai/V&V TAHUN 2026_FORMAT BA TK PUSAT - link.xlsx"
w=openpyxl.load_workbook(p,read_only=True,data_only=True)
s=w["DATABASE >= 2 Meter"]
rows=[]
for rn,row in enumerate(s.iter_rows(min_row=8,values_only=True),8):
    bridge_id=row[1] if len(row)>1 else None
    name=row[12] if len(row)>12 else None
    length=row[25] if len(row)>25 else None
    nk=row[58] if len(row)>58 else None
    if bridge_id:
        rows.append((rn,str(bridge_id),str(name or ''),length,nk))
print('bridge rows',len(rows),'NK distribution',Counter(str(x[4]) for x in rows))
for nk,count in Counter(str(x[4]) for x in rows).most_common():
    vals=[x for x in rows if str(x[4])==nk]
    length=sum(x[3] for x in vals if isinstance(x[3],(int,float)))
    print('NK',nk,'count',count,'length_m',length,'example',vals[:2])
print('A4 headings:')
s=w['A.4 NILAI KONDISI']
for rn,row in enumerate(s.iter_rows(min_row=1,max_row=s.max_row,min_col=2,max_col=4,values_only=True),1):
    if any(isinstance(v,str) and ('Nilai Kondisi' in v or 'kondisi' in v.lower()) for v in row):
        print(rn, row)
