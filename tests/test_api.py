from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)

def test_static_and_api():
    assert client.get('/').status_code==200
    assert client.get('/static/app.js').status_code==200
    assert client.get('/assets/world.geojson').status_code==200
    assert client.get('/api/health').json()['data_source']=='demo'
    assert len(client.get('/api/data').json()['data']['ports'])==8

def test_graph_schema():
    g=client.get('/api/graph').json()
    assert len(g['nodes'])==30 and len(g['edges'])==69
    assert {n['label'] for n in g['nodes']}=={'Ship','Port','Regulation','WeatherZone','Route','Leg'}

def test_optimization():
    r=client.post('/api/optimize',json={})
    assert r.status_code==200 and r.json()['status']=='optimal'

def test_validation():
    for payload in [{'deadline':-1},{'ship':'untrusted'},{'max_wave':100},{'fuel_weight':0,'time_weight':0,'comfort_weight':0}]:
        assert client.post('/api/optimize',json=payload).status_code==422

def test_sensitivity_and_education():
    assert len(client.post('/api/sensitivity',json={}).json())==5
    assert client.get('/api/education').json()['objective']==2200
    assert client.get('/api/education?resource=-5').status_code==422

def test_neo4j_failure_is_visible_not_silent_fallback(monkeypatch):
    monkeypatch.setenv('NEREIS_DATA_SOURCE','neo4j'); monkeypatch.delenv('NEO4J_PASSWORD',raising=False)
    r=client.get('/api/data')
    assert r.status_code==503
    assert 'Source indisponible' in r.json()['detail']
