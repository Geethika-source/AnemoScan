import sys, json, html
from pathlib import Path
import xml.etree.ElementTree as ET
from openpyxl import Workbook
p=Path(sys.argv[1]); rows=[]
for f in sorted(p.rglob('*.xml')):
    for t in ET.parse(f).iter('testcase'):
        status=next((s for s in ('error','failure','skipped') if t.find(s) is not None),'passed')
        rows.append(dict(source=str(f.relative_to(p)),test=t.get('classname','')+'.'+t.get('name',''),status=status,duration=t.get('time','')))
wb=Workbook(); ws=wb.active; ws.append(['Source','Test ID','Status','Duration (s)'])
for r in rows: ws.append(list(r.values()))
wb.save(p/'summary.xlsx'); (p/'summary.json').write_text(json.dumps(rows,indent=2))
counts={s:sum(r['status']==s for r in rows) for s in ('passed','failure','error','skipped')}
(p/'summary.md').write_text('# QA summary\n\n'+str(counts)+'\nMissing reports are not evidence of passing tests.\n')
(p/'index.html').write_text('<html><meta charset="utf-8"><h1>AnemoScan QA summary</h1><p>'+html.escape(str(counts))+'</p><p>Missing reports are not evidence of passing tests.</p></html>')
