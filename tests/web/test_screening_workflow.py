import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from test_screening_ui import driver, start, personal, button

def field(d,p): return d.find_element(By.CSS_SELECTOR,f'input[placeholder="e.g. {p}"]')
def cbc(d):
    start(d); personal(d)
    field(d,'12.5').send_keys('15'); field(d,'85').send_keys('90')
def additional(d):
    cbc(d); button(d,'Continue').click()
def clinical(d):
    additional(d); button(d,'Continue').click()
@pytest.mark.parametrize('p,maxval',[('20',100000),('2',1000),('25',100),('80',250),('100',250)])
@pytest.mark.parametrize('offset',[-100,-10,-1,-.1,.01,.1,1,10,100,1000])
def test_additional_invalid(driver,p,maxval,offset):
    additional(driver); f=field(driver,p); f.send_keys(str(offset if offset<0 else maxval+offset)); assert not driver.execute_script('return arguments[0].checkValidity()',f)
@pytest.mark.parametrize('lo,hi',[('','90'),('80',''),('0','90'),('90','90'),('100','80'),('1','0'),('80','79.9'),('100','99'),('250','250'),('0','0')])
def test_mcv_reference_rejected(driver,lo,hi):
    additional(driver)
    if lo: field(driver,'80').send_keys(lo)
    if hi: field(driver,'100').send_keys(hi)
    button(driver,'Continue').click(); assert 'Enter both MCV reference limits' in driver.find_element(By.CSS_SELECTOR,'[role=alert]').text
@pytest.mark.parametrize('lo,hi',[('',''),('80','100'),('1','2'),('79.9','80'),('100','101'),('249','250'),('0.1','0.2'),('70','110'),('60','120'),('85','95')])
def test_mcv_reference_accepted(driver,lo,hi):
    additional(driver)
    if lo: field(driver,'80').send_keys(lo)
    if hi: field(driver,'100').send_keys(hi)
    button(driver,'Continue').click(); assert driver.find_element(By.CSS_SELECTOR,'form h2').text=='Clinical information (optional)'
@pytest.mark.parametrize('index,name',list(enumerate(['fatigue','weakness','dizziness','breathlessness','pallor','chest pain','fainting','breathlessness at rest'])))
@pytest.mark.parametrize('selected',[True,False])
def test_symptom_review(driver,index,name,selected):
    clinical(driver); f=driver.find_elements(By.CSS_SELECTOR,'input[type=checkbox]')[index]; f.click()
    if not selected: f.click()
    button(driver,'Review information').click(); assert driver.find_elements(By.CSS_SELECTOR,'.review dd')[-1].text==(name if selected else 'None reported')
@pytest.mark.parametrize('index,key',list(enumerate(['chronic inflammation','kidney disease','heavy bleeding'])))
@pytest.mark.parametrize('value,label',[('yes','Yes'),('no','No'),('unknown','Unknown')])
def test_history_review(driver,index,key,value,label):
    clinical(driver); Select(driver.find_elements(By.TAG_NAME,'select')[index]).select_by_value(value); button(driver,'Review information').click(); pairs=dict(zip([x.text for x in driver.find_elements(By.CSS_SELECTOR,'.review dt')],[x.text for x in driver.find_elements(By.CSS_SELECTOR,'.review dd')])); assert pairs[key]==label
@pytest.mark.parametrize('p,value',[('12.5','10'),('85','75'),('4.5','5'),('29','25'),('33','32'),('13.5','18')])
def test_cbc_back_retains_value(driver,p,value):
    cbc(driver); f=field(driver,p); f.clear(); f.send_keys(value); button(driver,'Continue').click(); button(driver,'Back').click(); assert field(driver,p).get_attribute('value')==value
