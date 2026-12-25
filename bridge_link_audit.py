import openpyxl
p=r"D:/Hermes ai/V&V TAHUN 2026_FORMAT BA TK PUSAT - link.xlsx"
w=openpyxl.load_workbook(p,read_only=True,data_only=True)
s=w["DATABASE >= 2 Meter"]
bridge_links={}
for row in s.iter_rows(min_row=8,values_only=True):
    if len(row)>58 and row[1] and isinstance(row[58],(int,float)) and not isinstance(row[58],bool) and 0<=row[58]<=5:
        link=str(row[4]).strip() if row[4] is not None else ""
        bridge_links[link]=bridge_links.get(link,0)+1
r=openpyxl.load_workbook(r"D:/Hermes ai/Stripmap 2026 master 211226.xlsx",read_only=True,data_only=True)
road_ids={str(row[0]).strip():str(row[2] or "") for row in r["SMD Sem 1 26"].iter_rows(min_row=4,values_only=True) if row[0] and isinstance(row[3],(int,float)) and not isinstance(row[3],bool)}
print('unique bridge Kode Ruas',len(bridge_links),'mapped',sum(1 for k in bridge_links if k in road_ids),'unmapped',[(k,v) for k,v in bridge_links.items() if k not in road_ids][:80])
print('bridge counts by mapped road lintas')
from collections import Counter
c=Counter()
for k,v in bridge_links.items(): c[road_ids.get(k,'UNMAPPED')]+=v
print(c)
print('road lintas labels',sorted(set(road_ids.values())))
