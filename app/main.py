from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .models import Scenario
from .repository import load_data, graph_view
from .optimizer import solve, compare, sensitivity, graph_algorithms
from .education import linear_lab

ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title='NEREIS · Maritime Decision Lab',version='1.0.0',description='Démonstrateur universitaire de recherche opérationnelle. Données synthétiques.')

def data_source():
    try: return load_data()
    except Exception as e:
        raise HTTPException(503,'Source indisponible. Vérifiez Neo4j, les identifiants serveur et l’import du jeu de données.') from e

@app.get('/api/health')
def health():
    _,mode=data_source()
    return dict(status='ok',data_source=mode,synthetic=True)

@app.get('/api/data')
def dataset():
    data,mode=data_source()
    return dict(data=data,data_source=mode)

@app.post('/api/optimize')
def optimize(s:Scenario):
    data,mode=data_source(); result=solve(data,s); result['data_source']=mode
    return result

@app.post('/api/compare')
def comparison(s:Scenario): return compare(data_source()[0],s)

@app.post('/api/sensitivity')
def sensitivity_analysis(s:Scenario): return sensitivity(data_source()[0],s)

@app.post('/api/algorithms')
def algorithms(s:Scenario): return graph_algorithms(data_source()[0],s)

@app.get('/api/graph')
def graph():
    data,mode=data_source(); return dict(**graph_view(data),data_source=mode)

@app.get('/api/education')
def education(resource:float=Query(100,ge=40,le=140)): return linear_lab(resource)

@app.get('/')
def index(): return FileResponse(ROOT/'web'/'index.html')

app.mount('/assets',StaticFiles(directory=ROOT/'web'/'assets'),name='assets')
app.mount('/static',StaticFiles(directory=ROOT/'web'),name='static')
