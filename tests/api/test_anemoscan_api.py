"""HTTP integration tests for AnemoScan 0.4.5; synthetic inputs only."""
import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '08_Application' / 'backend'))
from app.main import app

BASE = dict(age_years=25, sex='male', pregnancy='no', smoking='no', hemoglobin=14, mcv=90, rbc_count=5, mch=28, mchc=33, rdw_cv=13)
ROUTES = ['/screen', '/api/screen', '/report', '/api/report']
BOUNDS = {'age_years':(0,120,False),'hemoglobin':(0,30,True),'mcv':(0,250,True),'rbc_count':(0,15,True),'mch':(0,100,True),'mchc':(0,60,True),'rdw_cv':(0,100,True),'ferritin':(0,100000,False),'crp':(0,1000,False),'tsat':(0,100,False),'mcv_reference_low':(0,250,True),'mcv_reference_high':(0,250,True)}
ENUMS = ['sex','pregnancy','smoking','gender','trimester','chronic_inflammation','kidney_disease','heavy_bleeding']
INVALID = [(f,v) for f,(lo,hi,exclusive) in BOUNDS.items() for v in [lo if exclusive else lo-1, hi+1, 'not-a-number']] + [(f,'invalid-option') for f in ENUMS] + [('symptoms',['invalid-symptom']),('symptoms',123)]

@pytest.fixture(scope='module')
def client():
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c

def test_health(client):
    r=client.get('/health'); assert r.status_code==200
    assert r.json()=={'status':'ok','model_status':'loaded','ml02_status':'withheld_research_only'}

def test_ready(client):
    r=client.get('/ready'); assert r.status_code==200; assert r.json()=={'status':'ready'}

def test_schema(client):
    r=client.get('/openapi.json'); assert r.status_code==200
    s=r.json(); assert set(['/health','/ready','/screen','/report']) <= set(s['paths'])
    assert set(s['components']['schemas']['ExtendedInput']['required'])=={'age_years','sex','hemoglobin','mcv'}

@pytest.mark.parametrize('route',ROUTES)
@pytest.mark.parametrize('field,value',INVALID,ids=[f'{f}-{v}' for f,v in INVALID])
def test_invalid_field(client,route,field,value):
    r=client.post(route,json={**BASE,field:value}); assert r.status_code==422, r.text[:500]
    assert any(field in e['loc'] for e in r.json()['detail'])

@pytest.mark.parametrize('route',ROUTES)
@pytest.mark.parametrize('field',['age_years','sex','hemoglobin','mcv'])
def test_missing_required(client,route,field):
    p=BASE.copy(); del p[field]
    r=client.post(route,json=p); assert r.status_code==422
    assert any(field in e['loc'] for e in r.json()['detail'])

@pytest.mark.parametrize('route',ROUTES)
def test_malformed_json(client,route):
    assert client.post(route,content='{',headers={'Content-Type':'application/json'}).status_code==422

SCENARIOS=[{}, {'hemoglobin':8,'mcv':70,'ferritin':8}, {'sex':'female','pregnancy':'yes','trimester':2,'hemoglobin':10.5}, {'age_years':4,'sex':'unknown','hemoglobin':10}, {'rbc_count':None,'mch':None,'mchc':None,'rdw_cv':None}, {'symptoms':['fatigue','pallor']}, {'symptoms':['chest_pain'],'hemoglobin':6}, {'crp':20,'ferritin':100,'tsat':15,'chronic_inflammation':'yes'}, {'kidney_disease':'yes'}, {'heavy_bleeding':'yes'}, {'smoking':'yes'}, {'mcv_reference_low':80,'mcv_reference_high':100}]
@pytest.mark.parametrize('changes',SCENARIOS)
def test_screen_alias(client,changes):
    p={**BASE,**changes}; a=client.post('/screen',json=p); b=client.post('/api/screen',json=p)
    assert a.status_code==b.status_code==200, (a.text[:500],b.text[:500])
    result=a.json(); assert 'btt_screening' in result and 'model_status' in result
    assert result['model_status']==result['btt_screening']['status']; assert result==b.json()

@pytest.mark.parametrize('route',['/report','/api/report'])
@pytest.mark.parametrize('name',['','Synthetic QA','A'*80])
def test_pdf(client,route,name):
    r=client.post(route,json={**BASE,'name':name}); assert r.status_code==200, r.text[:200] if r.status_code!=200 else ''
    assert r.headers['content-type'].startswith('application/pdf'); assert r.content.startswith(b'%PDF-')
    assert r.content.rstrip().endswith(b'%%EOF'); assert r.headers['cache-control']=='no-store'
    assert 'AnemoScan_Report.pdf' in r.headers['content-disposition']

@pytest.mark.parametrize('route',['/report','/api/report'])
def test_report_name_limit(client,route):
    r=client.post(route,json={**BASE,'name':'A'*81}); assert r.status_code==422
    assert any('name' in e['loc'] for e in r.json()['detail'])
