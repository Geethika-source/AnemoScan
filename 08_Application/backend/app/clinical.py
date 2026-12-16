"""Research-only WHO 2024 Hb screening; WHO 2024 Tables 3–5, unknown-quantity smoking adjustment; elevation not adjusted."""
from pydantic import BaseModel, Field
from typing import Literal

class ScreeningInput(BaseModel):
    age_years: float = Field(ge=0, le=120, allow_inf_nan=False)
    sex: Literal['female','male','unknown']
    pregnancy: Literal['yes','no','unknown'] = 'unknown'
    trimester: Literal[1,2,3] | None = None
    hemoglobin: float = Field(gt=0, le=30, allow_inf_nan=False)
    mcv: float = Field( gt=0, le=250, allow_inf_nan=False)
    smoking: Literal['yes','no','unknown'] = 'unknown'

def screen(x: ScreeningInput):
    a=x.age_years
    limits=None
    reason=None
    if x.pregnancy=='yes':
        if x.sex!='female' or not 15<=a<=49 or x.trimester is None:
            reason='Pregnancy pathway outside supported scope or incomplete context.'
        else: limits=(10.5,9.5,7) if x.trimester==2 else (11,10,7)
    elif 15<=a<=65 and x.sex=='female' and x.pregnancy!='no':
        reason='Pregnancy status required.'
    elif .5<=a<2: limits=(10.5,9.5,7)
    elif 2<=a<5: limits=(11,10,7)
    elif 5<=a<12: limits=(11.5,11,8)
    elif 12<=a<15: limits=(12,11,8)
    elif 15<=a<=65 and x.sex!='unknown': limits=(13 if x.sex=='male' else 12,11,8)
    else: reason='Population outside supported reference scope.'
    from decimal import Decimal
    notes=['Elevation not accounted for.']
    smoking=None if x.smoking=='unknown' else Decimal('0.3') if x.smoking=='yes' else Decimal('0')
    if smoking is None: notes.append('Hb correction incomplete.')
    if x.smoking=='yes': notes.append('Smoking adjustment uses WHO unknown cigarette quantity category; individual interpretation may vary.')
    h=Decimal(str(x.hemoglobin))-(smoking or Decimal(0))
    if h<=0: notes.append('Adjusted Hb is nonpositive; verify inputs and seek urgent clinical review.')
    provisional=True  # Elevation is not collected or adjusted.
    severity='undetermined'
    if limits and h>0:
        severity='not_anemic' if h>=Decimal(str(limits[0])) else 'mild' if h>=Decimal(str(limits[1])) else 'moderate' if h>=Decimal(str(limits[2])) else 'severe'
    reason=' '.join(([reason] if reason else [])+(['Provisional assessment.'] if provisional else [])+notes) or None
    adjustment={'measured_g_dl':x.hemoglobin,'adjusted_g_dl':float(h) if h>0 else None,'smoking_subtracted_g_dl':float(smoking) if smoking is not None else None,'provisional':provisional or h<=0}
    morphology='undetermined'
    if x.mcv is not None and 18<=a<=65 and x.pregnancy!='yes' and (x.sex=='male' or x.pregnancy=='no'):
        morphology='microcytic' if x.mcv<80 else 'macrocytic' if x.mcv>100 else 'normocytic'
    return {'severity':severity,'hemoglobin_adjustment':adjustment,'hemoglobin_cutoffs_g_dl':limits,'mcv_pattern':morphology,'limitation':reason,'model_status':'not_integrated','notice':'Research prototype; not a diagnosis. Seek professional interpretation.','source':'https://www.who.int/publications/i/item/9789240088542'}
