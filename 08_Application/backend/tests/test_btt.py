import pytest
import numpy as np
from app import btt
from app.btt import IntegratedInput, btt_screen
from app.main import screening

def sample(**changes):
    d=dict(age_years=25,sex='female',pregnancy='no',hemoglobin=11,mcv=70,mch=23,mchc=33,rdw_cv=14,rbc_count=4.8,smoking='no')
    d.update(changes)
    return IntegratedInput(**d)

@pytest.mark.parametrize('changes',[{'age_years':17},{'pregnancy':'yes'},{'pregnancy':'unknown'}])
def test_ineligible(changes):
    assert btt_screen(sample(**changes))['status']=='not_evaluated'

def test_missing():
    assert btt_screen(sample(mch=None))['missing_features']==['mch']

def test_unavailable(monkeypatch):
    def fail(): raise FileNotFoundError()
    monkeypatch.setattr(btt,'load_bundle',fail)
    assert btt_screen(sample())['status']=='unavailable'

def test_real_model():
    b=btt.load_bundle()
    x=sample()
    result=btt_screen(x)
    assert result['status']=='evaluated'
    import pandas as pd
    raw=b['pipeline'].predict_proba(pd.DataFrame([{f:getattr(x,f) for f in btt.FEATURES}]))[:,1]
    p=np.clip(raw,1e-7,1-1e-7)
    expected=b['calibrator'].predict_proba(np.log(p/(1-p)).reshape(-1,1))[0,1]
    assert result['probability']==pytest.approx(expected)

def test_combined():
    result=screening(sample())
    assert result['severity']=='mild'
    assert result['btt_screening']['status']=='evaluated'
