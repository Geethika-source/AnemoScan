import os
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

BASE_URL=os.getenv('BASE_URL','https://anemoscan.onrender.com')
@pytest.fixture(scope='module')
def driver():
    o=UiAutomator2Options().load_capabilities({'platformName':'Android','appium:automationName':'UiAutomator2','appium:udid':os.getenv('ANDROID_UDID','emulator-5554'),'appium:appPackage':'com.anemoscan.app','appium:appActivity':'.MainActivity','appium:noReset':True,'appium:newCommandTimeout':300})
    d=webdriver.Remote(os.getenv('APPIUM_URL','http://127.0.0.1:4725'),options=o)
    try:
        d.switch_to.context(WebDriverWait(d,60).until(lambda x:next((c for c in x.contexts if c=='WEBVIEW_com.anemoscan.app'),False)))
        yield d
    finally: d.quit()

def button(d, text):
    if text in ('Continue', 'Back', 'Review information'):
        d.execute_script(
            "if(document.activeElement) document.activeElement.blur();"
        )

    locator = (By.XPATH, f"//button[normalize-space(.)='{text}']")

    element = WebDriverWait(d, 20).until(
        EC.element_to_be_clickable(locator)
    )

    d.execute_script(
        "arguments[0].scrollIntoView({block:'center', inline:'nearest'});",
        element
    )

    return WebDriverWait(d, 20).until(
        EC.element_to_be_clickable(locator)
    )
def start(d):
    d.get(BASE_URL)
    WebDriverWait(d,180).until(EC.visibility_of_element_located((By.CSS_SELECTOR,'#name')))
    d.find_element(By.CSS_SELECTOR,'#name').send_keys('Synthetic QA')
    button(d,'Get started').click()
    d.find_element(By.CSS_SELECTOR,'nav button:nth-child(2)').click()

def personal(d):
    d.find_element(By.CSS_SELECTOR,'input[type=number]').send_keys('25')
    Select(d.find_element(By.TAG_NAME,'select')).select_by_value('male')
    button(d,'Continue').click()

@pytest.mark.parametrize('age',['-1','121','150','-0.5','120.01','999','-100','121.5'])
def test_invalid_age(driver,age):
    start(driver)
    field=driver.find_element(By.CSS_SELECTOR,'input[type=number]');field.send_keys(age)
    assert not driver.execute_script('return arguments[0].checkValidity()',field)

@pytest.mark.parametrize('age',['0','0.5','1','2','5','12','15','18','25','49','65','66','100','120'])
def test_valid_age(driver,age):
    start(driver)
    field=driver.find_element(By.CSS_SELECTOR,'input[type=number]');field.send_keys(age)
    assert driver.execute_script('return arguments[0].checkValidity()',field)

FIELDS=[('12.5',30),('4.5',15),('85',250),('29',100),('33',60),('13.5',100)]
@pytest.mark.parametrize('placeholder,maximum',FIELDS)
@pytest.mark.parametrize('offset',[-100,-10,-1,-0.1,0.01,0.1,1,10,100,1000])
def test_cbc_out_of_range(driver,placeholder,maximum,offset):
    start(driver);personal(driver)
    field=driver.find_element(By.CSS_SELECTOR,f'input[placeholder="e.g. {placeholder}"]')
    field.send_keys(str(offset if offset<0 else maximum+offset))
    assert not driver.execute_script('return arguments[0].checkValidity()',field)

@pytest.mark.parametrize('placeholder,maximum',FIELDS)
@pytest.mark.parametrize('fraction',[.001,.01,.05,.1,.15,.2,.25,.3,.35,.4,.45,.5,.55,.6,.65,.7,.75,.8,.85,.9,.95,.99,1])
def test_cbc_in_range(driver,placeholder,maximum,fraction):
    start(driver);personal(driver)
    field=driver.find_element(By.CSS_SELECTOR,f'input[placeholder="e.g. {placeholder}"]')
    field.send_keys(str(round(maximum*fraction,6)))
    assert driver.execute_script('return arguments[0].checkValidity()',field)

@pytest.mark.parametrize('page',['Dashboard','New screening','Research insights','About'])
def test_navigation(driver,page):
    start(driver)
    driver.find_element(By.XPATH,f"//nav/button[normalize-space(.)='{page}']").click()
    assert driver.find_element(By.TAG_NAME,'header').text=='Workspace / '+page

@pytest.mark.parametrize('placeholder,maximum',[('20',100000),('2',1000),('25',100),('80',250),('100',250)])
@pytest.mark.parametrize('fraction',[0,.001,.01,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.99,1])
def test_additional_input_range(driver,placeholder,maximum,fraction):
    start(driver);personal(driver)
    for p,v in [('12.5','15'),('85','90')]: driver.find_element(By.CSS_SELECTOR,f'input[placeholder="e.g. {p}"]').send_keys(v)
    button(driver,'Continue').click()
    field=driver.find_element(By.CSS_SELECTOR,f'input[placeholder="e.g. {placeholder}"]');field.send_keys(str(round(maximum*fraction,6)))
    assert driver.execute_script('return arguments[0].checkValidity()',field)

@pytest.mark.parametrize('dark',[True,False])
def test_mobile_theme(driver,dark):
    driver.get(BASE_URL)
    WebDriverWait(driver,180).until(EC.visibility_of_element_located((By.CSS_SELECTOR,'#name')))
    theme=driver.find_element(By.CSS_SELECTOR,'button.theme')
    if dark: theme.click()
    assert ('dark' in driver.find_element(By.CSS_SELECTOR,'.app').get_attribute('class').split()) == dark

@pytest.mark.parametrize('page',['Dashboard','New screening','Research insights','About'])
def test_mobile_active_navigation(driver,page):
    start(driver)
    driver.find_element(By.XPATH,f"//nav/button[normalize-space(.)='{page}']").click()
    assert driver.find_element(By.CSS_SELECTOR,'nav button.active').text==page

def test_native_package(driver):
    driver.switch_to.context('NATIVE_APP')
    try: assert driver.current_package=='com.anemoscan.app'
    finally: driver.switch_to.context('WEBVIEW_com.anemoscan.app')

def test_native_background_resume(driver):
    driver.switch_to.context('NATIVE_APP')
    try:
        driver.background_app(2)
        WebDriverWait(driver,30).until(lambda d:d.current_package=='com.anemoscan.app')
    finally: driver.switch_to.context('WEBVIEW_com.anemoscan.app')
    assert 'AnemoScan' in driver.title
