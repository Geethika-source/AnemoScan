from pydantic import Field, BaseModel
from datetime import date as Date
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
    return {'status':'ok','model_status':status}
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
    test_date: Date | None = None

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

class ComparisonInput(BaseModel):
    kind: str = Field(max_length=20)
    name: str = Field(max_length=80)
    date: Date
    rows: list[list[str]] = Field(max_length=20)
    notes: list[str] = Field(max_length=20)

@app.post('/api/comparison-report')
def comparison_report(data: ComparisonInput):
    from fastapi import HTTPException
    from .report import make_comparison_report
    if data.kind not in ('AnemoTrack','AnemoCompare') or not data.rows or any(len(row)>8 or any(len(c)>500 for c in row) for row in data.rows) or any(len(n)>1000 for n in data.notes):
        raise HTTPException(422,'Invalid comparison report')
    return Response(make_comparison_report(data),media_type='application/pdf',headers={'Cache-Control':'no-store','Content-Disposition':'attachment; filename=Comparison_Report.pdf'})

from fastapi import Request, HTTPException
from starlette.concurrency import run_in_threadpool
from .extract_report import extract
import asyncio
_extract_lock = asyncio.Lock()
@app.post('/extract-report')
@app.post('/api/extract-report')
async def extract_report(request: Request):
    if _extract_lock.locked():
        raise HTTPException(429, 'Another report is being processed. Try again.')
    async with _extract_lock:
        data=bytearray()
        async for chunk in request.stream():
            if len(data)+len(chunk)>8*1024*1024:
                raise HTTPException(413,'Report exceeds 8 MB.')
            data.extend(chunk)
        try:
            result=await run_in_threadpool(extract,bytes(data))
        except Exception:
            raise HTTPException(422,'Unable to read report. Use manual entry or a clear, unlocked PDF/image (maximum 10 pages).')
        return JSONResponse(result,headers={'Cache-Control':'no-store'})

frontend = Path(__file__).resolve().parents[1] / 'static'
if frontend.is_dir():
    app.mount('/', StaticFiles(directory=frontend, html=True), name='frontend')
