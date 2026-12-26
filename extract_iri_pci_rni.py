from __future__ import annotations
import json
import math
from pathlib import Path
import openpyxl

SOURCE = Path('D:/Hermes ai/Stripmap 2026 master 211226.xlsx')
OUTPUT = Path(__file__).with_name('iri-pci-rni-data.js')
SHEETS = {'rni':'RNI 26','s1':'IRI SEM 1 26 N','s2':'IRI SEM 2 26','pci':'PCI 2026 100'}

def num(v):
    try:
        n=float(v)
        return n if math.isfinite(n) else None
    except (TypeError,ValueError): return None

def extract():
    wb=openpyxl.load_workbook(SOURCE,read_only=True,data_only=True)
    out={k:{} for k in SHEETS}
    cols={'rni':('linkid','from_sta','to_sta','lane_code','lane_width'), 's1':('linkid','from_sta','to_sta','lane_code','iri'), 's2':('linkid','from_sta','to_sta','lane_code','iri S2'), 'pci':('linkid','sta_from','sta_to','lane_code','pci')}
    for key,name in SHEETS.items():
        ws=wb[name]
        header=next(ws.iter_rows(min_row=1,max_row=1,values_only=True))
        index={str(v).strip().lower():i for i,v in enumerate(header) if v is not None}
        required=cols[key]
        missing=[c for c in required if c.lower() not in index]
        if missing: raise ValueError(f'{name}: missing columns {missing}')
        if key=='pci' and index['pci']!=59: raise ValueError(f"PCI source 'pci' is {openpyxl.utils.get_column_letter(index['pci']+1)}, expected BH")
        if key=='rni' and index['lane_width']!=8: raise ValueError('RNI lane_width is not column I')
        for row in ws.iter_rows(min_row=2,values_only=True):
            route=str(row[index[required[0].lower()]] or '').strip()
            lane=str(row[index[required[3].lower()]] or '').strip().upper()
            start=num(row[index[required[1].lower()]])
            end=num(row[index[required[2].lower()]])
            if not route or not lane or start is None or end is None or end<=start: continue
            value=num(row[index[required[4].lower()]])
            k=f'{route}|{start:g}|{end:g}|{lane}'
            out[key][k]={'link':route,'from':start,'to':end,'lane':lane,'value':value}
    wb.close()
    merged={}
    for kind,records in out.items():
        for k,rec in records.items():
            target=merged.setdefault(k,{'link':rec['link'],'from':rec['from'],'to':rec['to'],'lane':rec['lane'],'rni':None,'iri1':None,'iri2':None,'pci':None})
            target[{'rni':'rni','s1':'iri1','s2':'iri2','pci':'pci'}[kind]]=rec['value']
    rows=sorted(merged.values(),key=lambda x:(x['link'],x['from'],x['lane']))
    return {'rows':rows,'counts':{k:len(v) for k,v in out.items()},'pciColumn':'BH','rniSheet':SHEETS['rni']}

if __name__=='__main__':
    result=extract()
    OUTPUT.write_text('window.IRI_PCI_RNI_DATA='+json.dumps(result,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    print(f"Wrote {OUTPUT.name}: combined={len(result['rows']):,}; source rows={result['counts']}")
