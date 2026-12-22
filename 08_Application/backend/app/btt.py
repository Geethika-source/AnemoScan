from pathlib import Path
from functools import lru_cache
import joblib
import numpy as np
import pandas as pd
from pydantic import Field
from .clinical import ScreeningInput

FEATURES = ['rbc_count','hemoglobin','mcv','mch','mchc','rdw_cv','age_years','sex']
MODEL_PATH = Path(__file__).resolve().parents[3] / '07_Model_Validation/HPLC/Final_Model_v1/btt_screening_model.joblib'

class IntegratedInput(ScreeningInput):
    rbc_count: float | None = Field(None, gt=0, le=15, allow_inf_nan=False)
    mch: float | None = Field(None, gt=0, le=100, allow_inf_nan=False)
    mchc: float | None = Field(None, gt=0, le=60, allow_inf_nan=False)
    rdw_cv: float | None = Field(None, gt=0, le=100, allow_inf_nan=False)

@lru_cache(maxsize=1)
def load_bundle():
    # Only load the locally trained, trusted artifact; never an uploaded pickle.
    b = joblib.load(MODEL_PATH)
    m = b['metadata']
    if m['features'] != FEATURES or m['calibration'] != 'Platt' or not np.isclose(m['threshold'], .019723560297682196, rtol=0, atol=1e-12):
        raise ValueError('Unexpected model metadata')
    return b

def btt_screen(x):
    result = {'status':'not_evaluated','probability':None,'classification':None,'notice':'BTT screening requires confirmation. Model limitations: no external validation; pregnancy eligibility in training was unverified; HPLC-normal controls were not confirmed to have iron deficiency.'}
    if not (18 <= x.age_years <= 65 and x.sex in ('male','female') and x.pregnancy == 'no'):
        return dict(result, reason='Outside supported population or pregnancy status unknown.')
    values = {f:getattr(x,f) for f in FEATURES}
    missing = [f for f,v in values.items() if v is None]
    if missing:
        return dict(result, reason='Missing required features', missing_features=missing)
    try:
        b = load_bundle()
        raw = b['pipeline'].predict_proba(pd.DataFrame([values],columns=FEATURES))[:,1]
        p = np.clip(raw,1e-7,1-1e-7)
        probability = float(b['calibrator'].predict_proba(np.log(p/(1-p)).reshape(-1,1))[0,1])
        if not np.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError('Invalid probability')
        threshold = float(b['metadata']['threshold'])
        return dict(result,status='evaluated',probability=probability,threshold=threshold,classification='screen_positive' if probability>=threshold else 'screen_negative')
    except Exception:
        return dict(result,status='unavailable',reason='Model loading or inference failed; no prediction issued.')
