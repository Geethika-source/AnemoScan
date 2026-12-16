import pytest
from app.assessment import ExtendedInput, assess
from app.clinical import screen

def run(**kw):
    d=dict(age_years=25,sex='female',pregnancy='no',hemoglobin=10,mcv=85,smoking='no')
    d.update(kw); x=ExtendedInput(**d); return assess(x,screen(x))
@pytest.mark.parametrize('kw,status',[({},'undetermined'),({'ferritin':10,'crp':2},'low_ferritin_supports_iron_deficiency'),({'ferritin':50,'crp':10},'low_ferritin_supports_iron_deficiency'),({'ferritin':80,'crp':10},'iron_deficiency_not_excluded'),({'ferritin':10},'undetermined'),({'pregnancy':'yes','trimester':2,'ferritin':10,'crp':2},'undetermined')])
def test_iron(kw,status): assert run(**kw)['iron_assessment']['status']==status

def test_morphology(): assert run(age_years=4,mcv=70,mcv_reference_low=72,mcv_reference_high=88)['mcv_pattern']=='microcytic'
def test_urgent(): assert run(symptoms=['chest_pain'])['urgent_symptoms']
def test_withheld(): assert run()['ml02_status']=='withheld_research_only'
def test_invalid_range():
    with pytest.raises(ValueError): run(mcv_reference_low=90,mcv_reference_high=80)

@pytest.mark.parametrize('gender,sex,preg,tri', [('female','female','unknown',None),('other','female','yes',None)])
def test_required_context(gender,sex,preg,tri):
    with pytest.raises(ValueError): run(gender=gender,sex=sex,pregnancy=preg,trimester=tri)

def test_other_reference():
    assert run(gender='other',sex='male')['severity']=='moderate'
