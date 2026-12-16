from typing import Literal
from pydantic import Field, model_validator
from .btt import IntegratedInput

class ExtendedInput(IntegratedInput):
    gender: Literal['female','male','other','prefer_not_to_say'] | None = None
    ferritin: float | None = Field(None, ge=0, le=100000, allow_inf_nan=False, description='Ferritin, ng/mL')
    crp: float | None = Field(None, ge=0, le=1000, allow_inf_nan=False, description='CRP, mg/L')
    tsat: float | None = Field(None, ge=0, le=100, allow_inf_nan=False, description='Transferrin saturation, percent')
    mcv_reference_low: float | None = Field(None, gt=0, le=250)
    mcv_reference_high: float | None = Field(None, gt=0, le=250)
    chronic_inflammation: Literal['yes','no','unknown'] = 'unknown'
    kidney_disease: Literal['yes','no','unknown'] = 'unknown'
    symptoms: list[Literal['fatigue','weakness','dizziness','breathlessness','pallor','chest_pain','fainting','breathlessness_at_rest']] = Field(default_factory=list)
    heavy_bleeding: Literal['yes','no','unknown'] = 'unknown'
    @model_validator(mode='after')
    def check_context(self):
        if self.sex=='female' and self.pregnancy=='unknown': raise ValueError('Pregnancy status required')
        if self.pregnancy=='yes' and self.trimester is None: raise ValueError('Trimester required')
        if self.pregnancy=='yes' and self.sex!='female': raise ValueError('Pregnancy context inconsistent with sex field')
        if self.trimester is not None and self.pregnancy!='yes': raise ValueError('Trimester requires pregnancy=yes')
        lo,hi=self.mcv_reference_low,self.mcv_reference_high
        if (lo is None)!=(hi is None) or (lo is not None and lo>=hi): raise ValueError('Supply both ordered MCV reference limits or neither')
        return self

def assess(x, result):
    findings=[]; next_steps=[]
    iron={'status':'undetermined','ferritin_cutoff_ng_ml':None,'source':'https://www.ncbi.nlm.nih.gov/books/NBK569877/table/fm-ch2.tab1/'}
    cutoff=None
    if x.pregnancy=='yes':
        if x.trimester==1 and x.crp is not None and x.crp<=5 and x.chronic_inflammation!='yes': cutoff=15
    elif .5<=x.age_years<=65 and (x.sex=='male' or x.pregnancy=='no' or x.age_years<12):
        if x.crp is not None and x.crp>5: cutoff=30 if x.age_years<5 else 70
        elif x.crp is not None and x.chronic_inflammation!='yes': cutoff=12 if x.age_years<5 else 15
    iron['ferritin_cutoff_ng_ml']=cutoff
    if x.ferritin is not None and cutoff is not None:
        iron['status']='low_ferritin_supports_iron_deficiency' if x.ferritin<cutoff else 'iron_deficiency_not_excluded'
    elif x.ferritin is not None:
        findings.append('Ferritin requires population and inflammation context for interpretation.')
    if x.tsat is not None and x.tsat<20: findings.append('Reduced TSAT supports restricted iron availability; it does not distinguish absolute deficiency from inflammation.')
    if x.ferritin is None or cutoff is None: next_steps.append('Consider ferritin and inflammation assessment with a clinician.')
    if x.chronic_inflammation=='yes' or x.kidney_disease=='yes' or (x.crp is not None and x.crp>5):
        findings.append('Inflammation or kidney disease may contribute to anemia; coexistence with iron deficiency is possible.')
    if x.pregnancy=='yes': findings.append('Pregnancy requires obstetric interpretation; ferritin criteria are limited by trimester and inflammation.')
    if x.symptoms: findings.append('Reported symptoms are nonspecific and require clinical interpretation.')
    if x.heavy_bleeding=='yes': next_steps.append('Seek clinical assessment of blood loss.')
    if x.mcv is not None and x.mcv_reference_low is not None:
        result['mcv_pattern']='microcytic' if x.mcv<x.mcv_reference_low else 'macrocytic' if x.mcv>x.mcv_reference_high else 'normocytic'
        result['mcv_reference_source']='user_supplied_laboratory_range'
    if result['mcv_pattern']=='undetermined': next_steps.append('Provide MCV and an appropriate laboratory reference range where needed.')
    if iron['status']=='low_ferritin_supports_iron_deficiency' and result['severity'] in ('mild','moderate','severe'): findings.append('Anemia and low ferritin coexist; iron deficiency may contribute, but other causes are not excluded.')
    urgent=bool(set(x.symptoms)&{'chest_pain','fainting','breathlessness_at_rest'})
    if urgent: next_steps.insert(0,'If chest pain, fainting or breathlessness at rest is current or severe, seek emergency care now.')
    elif result['severity']=='severe': next_steps.insert(0,'Seek prompt medical assessment for severe anemia.')
    if result['severity'] in ('mild','moderate'): next_steps.append('Arrange medical consultation to investigate anemia and discuss follow-up testing.')
    if result['severity']=='undetermined' or result.get('limitation'): next_steps.append('Review hemoglobin interpretation with a clinician; population or adjustment information may be needed.')
    if iron['status']=='low_ferritin_supports_iron_deficiency': next_steps.append('Discuss low ferritin and possible causes with a clinician. Do not start iron supplements solely on this screening result.')
    if result.get('btt_screening',{}).get('classification')=='screen_positive': next_steps.append('Discuss confirmatory hemoglobin analysis with a clinician; screening does not establish carrier status.')
    if not next_steps: next_steps.append('Review findings with a healthcare professional, especially if symptoms persist.')
    result.update(iron_assessment=iron,clinical_findings=findings,suggested_next_steps=next_steps,urgent_symptoms=urgent,ml02_status='withheld_research_only')
    return result
