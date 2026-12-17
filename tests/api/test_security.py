import pytest
from test_anemoscan_api import client, BASE

@pytest.mark.parametrize('route', ['/report', '/api/report'])
@pytest.mark.parametrize('name', ['<script>alert(1)</script>', '<b>Test</b>', '<img/>', '<a>Test</a>', 'A & B', 'Test < Patient >', '../test.pdf', '../../test.pdf'])
def test_report_safe_text(client, route, name):
    r = client.post(route, json=dict(BASE, name=name))
    assert r.status_code == 200
    assert r.content.startswith(b'%PDF-')
    assert r.content.rstrip().endswith(b'%%EOF')
    assert r.headers['cache-control'] == 'no-store'
    assert r.headers['content-disposition'] == 'attachment; filename=AnemoScan_Report.pdf'

@pytest.mark.parametrize('route', ['/screen', '/api/screen'])
@pytest.mark.parametrize('body', ['{"age_years":', '[]', 'null', '123'])
def test_invalid_body(client, route, body):
    r = client.post(route, content=body, headers={'Content-Type': 'application/json'})
    assert r.status_code == 422
    assert 'Traceback' not in r.text

@pytest.mark.parametrize('route', ['/screen', '/api/screen', '/report', '/api/report'])
@pytest.mark.parametrize('method', ['PUT', 'DELETE'])
def test_method(client, route, method):
    assert client.request(method, route, json=BASE).status_code == 405

@pytest.mark.parametrize('path', ['/.env', '/.git/config', '/Dockerfile', '/requirements-production.txt'])
def test_sensitive_file(client, path):
    assert client.get(path).status_code in (403, 404)

@pytest.mark.parametrize('route', ['/screen', '/api/screen'])
@pytest.mark.parametrize('changes', [{'sex': 'male', 'pregnancy': 'yes', 'trimester': 1}, {'mcv_reference_low': 100, 'mcv_reference_high': 80}])
def test_context(client, route, changes):
    assert client.post(route, json=dict(BASE, **changes)).status_code == 422
