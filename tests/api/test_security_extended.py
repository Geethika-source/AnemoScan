"""Additional defensive API checks using synthetic inputs only."""
import json
import pytest
from test_anemoscan_api import client, BASE, ROUTES, BOUNDS

@pytest.mark.parametrize('route', ROUTES)
@pytest.mark.parametrize('field', list(BOUNDS))
@pytest.mark.parametrize('value', [[], {}, 'NaN', 'Infinity', '-Infinity', '1e999'])
def test_numeric_type_and_finiteness(client, route, field, value):
    r = client.post(route, json={**BASE, field:value})
    assert r.status_code == 422, r.text[:300]
    assert any(field in e['loc'] for e in r.json()['detail'])

@pytest.mark.parametrize('route', ROUTES)
@pytest.mark.parametrize('changes', [
    {'sex':'female','pregnancy':'unknown'},
    {'sex':'female','pregnancy':'yes','trimester':None},
    {'pregnancy':'no','trimester':2},
    {'mcv_reference_low':80},
    {'mcv_reference_high':100},
    {'mcv_reference_low':90,'mcv_reference_high':90},
    {'symptoms':[None]}, {'symptoms':[{}]}, {'symptoms':{'fatigue':True}},
    {'sex':[]}, {'pregnancy':{}}, {'smoking':[]},
])
def test_structural_context_rejection(client, route, changes):
    r = client.post(route, json={**BASE, **changes})
    assert r.status_code == 422, r.text[:300]
    assert 'Traceback' not in r.text

@pytest.mark.parametrize('route', ['/screen','/api/screen'])
@pytest.mark.parametrize('changes', [
    {'age_years':17}, {'age_years':66}, {'sex':'unknown'},
    {'sex':'female','pregnancy':'yes','trimester':2},
    {'pregnancy':'unknown'}, {'rbc_count':None}, {'mch':None},
    {'mchc':None}, {'rdw_cv':None},
])
def test_model_withholds_unsupported_prediction(client, route, changes):
    r=client.post(route,json={**BASE,**changes})
    assert r.status_code==200, r.text[:300]
    b=r.json()['btt_screening']
    assert b['status']=='not_evaluated'
    assert b['probability'] is None and b['classification'] is None

@pytest.mark.parametrize('path', ['/app/main.py','/app/btt.py','/app/clinical.py','/requirements.txt','/.git/HEAD','/.git/index','/.env.local','/btt_screening_model.joblib'])
def test_internal_resources_not_served(client,path):
    assert client.get(path).status_code in (403,404)
