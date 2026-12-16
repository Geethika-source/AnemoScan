import pytest
from app.clinical import ScreeningInput, screen
@pytest.mark.parametrize('age,sex,preg,tri,hb,expected',[(25,'male','no',None,13,'not_anemic'),(25,'male','no',None,12.9,'mild'),(25,'female','no',None,8,'moderate'),(25,'female','no',None,7.9,'severe'),(25,'female','yes',2,10.5,'not_anemic'),(25,'female','yes',1,7,'moderate'),(1,'unknown','no',None,9.5,'mild'),(4,'unknown','no',None,10,'mild'),(10,'unknown','no',None,11,'mild'),(14,'unknown','no',None,12,'not_anemic'),(70,'male','no',None,10,'undetermined'),(25,'female','unknown',None,10,'undetermined')])
def test_thresholds(age,sex,preg,tri,hb,expected):
    assert screen(ScreeningInput(age_years=age,sex=sex,pregnancy=preg,trimester=tri,hemoglobin=hb,mcv=85,smoking='no'))['severity']==expected
