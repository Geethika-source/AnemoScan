import sys, os, json, html, xml.etree.ElementTree as ET
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
p=Path(sys.argv[1]); p.mkdir(parents=True,exist_ok=True)
expected={'unit':41,'api':227,'selenium':405,'appium':413,'security':402}
rows=[]; summaries=[]
for suite,n in expected.items():
    files=list(p.rglob(suite+'.xml'))
    if suite=='security' and not files: files=list(p.rglob('security_full_results.xml'))
    start=len(rows); errors=[]
    for f in files:
        try: tree=ET.parse(f)
        except ET.ParseError as e: errors.append(str(e)); continue
        for t in tree.iter('testcase'):
            status=next((s for s in ('error','failure','skipped') if t.find(s) is not None),'passed')
            detail=t.find(status)
            rows.append([suite,t.get('classname','')+'.'+t.get('name',''), 'See test source', 'Assertion passed' if status=='passed' else ((detail.get('message','') or detail.text or status)[:2000] if detail is not None else status),status,float(t.get('time','0')),str(f.relative_to(p))])
    subset=rows[start:]; counts={s:sum(r[4]==s for r in subset) for s in ('passed','failure','error','skipped')}
    summaries.append(dict(suite=suite,expected=n,observed=len(subset),**counts,report_status='missing' if not files else 'incomplete' if errors or len(subset)!=n else 'present'))
headers=['Suite','Test ID / description','Expected result','Actual result','Status','Duration (s)','Source']
wb=Workbook(); ws=wb.active; ws.title='Test details'; ws.append(headers)
for r in rows:
    ws.append([("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for v in r])
s=wb.create_sheet('Suite summary'); s.append(list(summaries[0])); [s.append(list(r.values())) for r in summaries]
for sheet in wb:
    sheet.freeze_panes='A2'; sheet.auto_filter.ref=sheet.dimensions
    for c in sheet[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='23465C')
    for i in range(1,sheet.max_column+1): sheet.column_dimensions[get_column_letter(i)].width= min(65,max(16,len(str(sheet.cell(1,i).value))+3))
wb.save(p/'summary.xlsx')
run=os.getenv('GITHUB_RUN_ID','local'); url=os.getenv('GITHUB_SERVER_URL','https://github.com')+'/'+os.getenv('GITHUB_REPOSITORY','')+'/actions/runs/'+run
jobs=json.loads(os.getenv('QA_JOB_RESULTS','{}'))
data=dict(run=run,url=url,jobs=jobs,suites=summaries,tests=[dict(zip(headers,r)) for r in rows])
(p/'summary.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
cols=list(summaries[0]); esc=lambda x:html.escape(str(x))
md=['# AnemoScan QA summary',f'Run: {run}',f'Job results: {jobs}','| '+' | '.join(cols)+' |','| '+' | '.join(['---']*len(cols))+' |']+['| '+' | '.join(map(str,r.values()))+' |' for r in summaries]
(p/'summary.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
table='<table><thead><tr>'+''.join('<th>'+esc(c)+'</th>' for c in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in r.values())+'</tr>' for r in summaries)+'</tbody></table>'
(p/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>AnemoScan QA</title><style>body{font:16px system-ui;max-width:1100px;margin:40px auto;padding:16px}table{border-collapse:collapse;width:100%}td,th{padding:10px;border:1px solid #bbb}th{background:#23465c;color:white}</style><h1>AnemoScan QA</h1><p>Run '+esc(run)+'</p><p>'+esc(jobs)+'</p>'+table+'<p>Missing reports are not passing tests. Expected assertions are in test source.</p><p><a href="summary.xlsx">Excel</a> | <a href="summary.json">JSON</a> | <a href="summary.md">Markdown</a></p>',encoding='utf-8')
