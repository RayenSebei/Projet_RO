"""Idempotent import, scoped to :Nereis; does not delete user data."""
import json
import os
from .repository import fixture, driver


def seed():
    data=fixture()
    with driver() as db:
        database=os.environ.get('NEO4J_DATABASE','neo4j')
        db.execute_query('CREATE CONSTRAINT nereis_id IF NOT EXISTS FOR (n:Nereis) REQUIRE n.id IS UNIQUE',database_=database)
        for key,label in [('ships','Ship'),('ports','Port'),('zones','WeatherZone'),('regulations','Regulation'),('legs','Leg')]:
            rows=[]
            for item in data[key]:
                p=dict(item)
                if 'coordinates' in p: p['coordinates_json']=json.dumps(p.pop('coordinates'))
                rows.append(p)
            db.execute_query(f'UNWIND $rows AS row MERGE (n:Nereis:{label} {{id:row.id}}) SET n += row',rows=rows,database_=database)
        db.execute_query('MERGE (r:Nereis:Route {id:"MED_ROUTE"}) SET r.name="Corridors méditerranéens"',database_=database)
        for l in data['legs']:
            db.execute_query('MATCH (l:Leg:Nereis {id:$id}), (a:Port:Nereis {id:$origin}), (b:Port:Nereis {id:$destination}), (w:WeatherZone:Nereis {id:$zone}), (r:Route:Nereis {id:"MED_ROUTE"}), (reg:Regulation:Nereis {id:"MED_ECA"}) MERGE (l)-[:DEPARTS_FROM]->(a) MERGE (l)-[:ARRIVES_AT]->(b) MERGE (l)-[:CROSSES]->(w) MERGE (l)-[:SUBJECT_TO]->(reg) MERGE (r)-[:HAS_LEG]->(l)',parameters_={k:l[k] for k in ('id','origin','destination','zone')},database_=database)
        db.execute_query('MATCH (s:Ship:Nereis), (r:Route:Nereis {id:"MED_ROUTE"}), (reg:Regulation:Nereis {id:"MED_ECA"}) MERGE (s)-[:CAN_SAIL]->(r) MERGE (reg)-[:APPLIES_TO]->(s)',database_=database)
        db.execute_query('MERGE (d:NereisDataset {id:$id}) SET d.payload=$payload',id='med-v1',payload=json.dumps(data,ensure_ascii=False),database_=database)
    print('Neo4j: import terminé, 30 nœuds métier et relations disponibles.')

if __name__=='__main__': seed()
