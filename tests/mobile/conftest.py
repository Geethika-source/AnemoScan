import pathlib
import pytest

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome=yield
    report=outcome.get_result()
    if report.failed and report.when=='call':
        d=item.funcargs.get('driver')
        if d:
            try:
                import hashlib
                folder=pathlib.Path('tests/screenshots/mobile'); folder.mkdir(parents=True,exist_ok=True)
                d.save_screenshot(str(folder/(hashlib.sha256(item.nodeid.encode()).hexdigest()[:16]+'.png')))
            except Exception as exc:
                report.sections.append(('Screenshot error',str(exc)))
