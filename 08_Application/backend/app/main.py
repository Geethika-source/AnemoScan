from pydantic import Field
from fastapi import FastAPI
from .clinical import screen
from .btt import btt_screen, load_bundle
from .assessment import ExtendedInput, assess
app=FastAPI(title='AnemoScan',version='0.4.5')
@app.get('/health')
def health():
    try:
        load_bundle()
        status='loaded'
    except Exception:
        status='unavailable'
    return {'status':'ok','model_status':status,'ml02_status':'withheld_research_only'}
@app.post('/screen')
def screening(data: ExtendedInput):
    result=screen(data)
    result['btt_screening']=btt_screen(data)
    result['model_status']=result['btt_screening']['status']
    return assess(data,result) if isinstance(data,ExtendedInput) else result

from fastapi.responses import Response
from .report import make_report
class ReportInput(ExtendedInput):
    name: str = Field(default='', max_length=80)

@app.post('/report')
def report(data: ReportInput):
    return Response(make_report(data, screening(data)), media_type='application/pdf', headers={'Content-Disposition':'attachment; filename=AnemoScan_Report.pdf','Cache-Control':'no-store'})
