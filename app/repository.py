"""An explicit data-source switch: no silent fallback from Neo4j to JSON."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    return json.loads((ROOT/'data'/'mediterranean.json').read_text(encoding='utf-8'))


def driver():
    from neo4j import GraphDatabase
    password = os.environ.get('NEO4J_PASSWORD')
    if not password:
        raise RuntimeError('NEO4J_PASSWORD doit être défini pour le mode Neo4j.')
    return GraphDatabase.driver(os.environ.get('NEO4J_URI','bolt://localhost:7687'),auth=(os.environ.get('NEO4J_USER','neo4j'),password),connection_timeout=5)


def load_data():
    mode=os.environ.get('NEREIS_DATA_SOURCE','demo')
    if mode not in ('demo','neo4j'):
        raise RuntimeError('NEREIS_DATA_SOURCE doit valoir demo ou neo4j.')
    if mode=='demo':
        return fixture(), 'demo'
    with driver() as db:
        records,_,_=db.execute_query('MATCH (d:NereisDataset {id:$id}) RETURN d.payload AS payload',id='med-v1',database_=os.environ.get('NEO4J_DATABASE','neo4j'))
        if not records:
            raise RuntimeError('Graphe vide : exécuter python -m app.seed_neo4j.')
        data=json.loads(records[0]['payload'])
        # Route, technical, regulatory and weather values come from graph entities.
        for label,key in [('Ship','ships'),('Port','ports'),('WeatherZone','zones'),('Regulation','regulations')]:
            rows,_,_=db.execute_query(f'MATCH (n:{label}:Nereis) RETURN properties(n) AS p ORDER BY n.id',database_=os.environ.get('NEO4J_DATABASE','neo4j'))
            data[key]=[dict(r['p']) for r in rows]
        rows,_,_=db.execute_query('MATCH (l:Leg:Nereis)-[:DEPARTS_FROM]->(a:Port), (l)-[:ARRIVES_AT]->(b:Port), (l)-[:CROSSES]->(w:WeatherZone) RETURN properties(l) AS p, a.id AS origin, b.id AS destination, w.id AS zone ORDER BY l.id',database_=os.environ.get('NEO4J_DATABASE','neo4j'))
        data['legs']=[]
        for r in rows:
            p=dict(r['p']); p['coordinates']=json.loads(p.pop('coordinates_json'))
            p.update(origin=r['origin'],destination=r['destination'],zone=r['zone'])
            data['legs'].append(p)
        if not all(data[k] for k in ('ships','ports','zones','legs','regulations')):
            raise RuntimeError('Graphe incomplet.')
        return data,'neo4j'


def graph_view(data):
    nodes=[]; edges=[]
    for key,label in [('ships','Ship'),('ports','Port'),('zones','WeatherZone'),('regulations','Regulation'),('legs','Leg')]:
        for v in data[key]:
            nodes.append(dict(id=v['id'],label=label,name=v.get('name',v['id']),properties=v))
    nodes.append(dict(id='MED_ROUTE',label='Route',name='Corridors méditerranéens',properties={'id':'MED_ROUTE'}))
    for l in data['legs']:
        for target,kind in [(l['origin'],'DEPARTS_FROM'),(l['destination'],'ARRIVES_AT'),(l['zone'],'CROSSES'),('MED_ECA','SUBJECT_TO')]:
            edges.append(dict(source=l['id'],target=target,type=kind))
        edges.append(dict(source='MED_ROUTE',target=l['id'],type='HAS_LEG'))
    for s in data['ships']:
        edges.append(dict(source=s['id'],target='MED_ROUTE',type='CAN_SAIL'))
        edges.append(dict(source='MED_ECA',target=s['id'],type='APPLIES_TO'))
    return dict(nodes=nodes,edges=edges)
