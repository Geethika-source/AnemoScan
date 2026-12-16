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

# Production same-origin API; original routes remain available for local Vite.
app.add_api_route('/api/screen', screening, methods=['POST'], include_in_schema=False)
app.add_api_route('/api/report', report, methods=['POST'], include_in_schema=False)
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
@app.get('/ready')
def ready():
    try:
        load_bundle()
        return {'status':'ready'}
    except Exception:
        return JSONResponse({'status':'model unavailable'}, status_code=503)

frontend = Path(__file__).resolve().parents[1] / 'static'
if frontend.is_dir():
    app.mount('/', StaticFiles(directory=frontend, html=True), name='frontend')
