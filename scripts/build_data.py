"""Reproducible, synthetic Mediterranean research fixture; no live feeds."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ports = [
    ('BCN','Barcelone','Espagne',2.17,41.35,12.0,360,0,120,3),
    ('MRS','Marseille','France',5.35,43.30,11.5,350,0,45,4),
    ('AJA','Ajaccio','France',8.74,41.92,9.0,300,10,65,2),
    ('CAG','Cagliari','Italie',9.11,39.20,10.0,320,18,90,3),
    ('CIV','Civitavecchia','Italie',11.78,42.09,12.5,360,15,80,4),
    ('NAP','Naples','Italie',14.27,40.83,11.0,340,24,90,3),
    ('PMO','Palerme','Italie',13.36,38.12,10.5,330,24,105,2),
    ('TUN','La Goulette','Tunisie',10.30,36.81,10.5,350,0,120,3),
]
zones = [
    dict(id='LION',name='Golfe du Lion',lon=4.5,lat=42.1,wave=1.2,wind=15),
    dict(id='BALEAR',name='Bassin des Baléares',lon=5.2,lat=39.7,wave=0.8,wind=10),
    dict(id='CORSICA',name='Mer de Corse',lon=8.0,lat=40.4,wave=1.0,wind=12),
    dict(id='TYRRH',name='Mer Tyrrhénienne',lon=12.0,lat=40.0,wave=0.7,wind=9),
    dict(id='SICILY',name='Canal de Sicile',lon=11.2,lat=37.7,wave=0.9,wind=11),
]
# Navigable corridors are schematic polylines; distances are scenario inputs.
legs = [
 ('BCN','MRS',205,'LION',[[2.17,41.35],[3.2,41.4],[4.6,42.5],[5.35,43.30]]),
 ('BCN','AJA',335,'BALEAR',[[2.17,41.35],[4.5,41.0],[7.5,41.3],[8.74,41.92]]),
 ('BCN','CAG',440,'BALEAR',[[2.17,41.35],[4.5,39.8],[7.8,38.6],[8.9,38.8],[9.11,39.20]]),
 ('MRS','AJA',190,'LION',[[5.35,43.30],[6.2,42.5],[7.8,41.8],[8.74,41.92]]),
 ('MRS','CIV',350,'LION',[[5.35,43.30],[7.0,43.4],[9.6,43.3],[10.5,42.7],[11.78,42.09]]),
 ('AJA','CAG',225,'CORSICA',[[8.74,41.92],[7.8,41.3],[7.7,39.5],[8.5,38.7],[9.11,39.20]]),
 ('AJA','CIV',205,'CORSICA',[[8.74,41.92],[8.3,41.5],[8.9,41.3],[9.7,41.4],[11.78,42.09]]),
 ('CAG','PMO',240,'TYRRH',[[9.11,39.20],[9.5,38.9],[11.0,38.7],[13.36,38.12]]),
 ('CAG','TUN',170,'SICILY',[[9.11,39.20],[9.6,38.5],[10.6,37.4],[10.30,36.81]]),
 ('CIV','NAP',135,'TYRRH',[[11.78,42.09],[12.6,41.2],[13.9,40.6],[14.27,40.83]]),
 ('CIV','PMO',280,'TYRRH',[[11.78,42.09],[11.7,40.8],[12.6,39.2],[13.36,38.12]]),
 ('NAP','PMO',190,'TYRRH',[[14.27,40.83],[13.8,40.0],[13.36,38.12]]),
 ('PMO','TUN',200,'SICILY',[[13.36,38.12],[12.3,38.4],[11.0,37.8],[10.6,37.4],[10.30,36.81]]),
]
data = dict(
    version='1.0.0', provenance='Scénario synthétique pédagogique — 20 octobre 2026',
    departure='2026-10-20T06:00:00Z',
    ships=[dict(id='AURORA',name='Aurora',class_name='Paquebot de croisière · classe Horizon',length=285,beam=32,draft=7.8,passengers=2400,max_speed=22,ref_speed=18,ref_fuel=3.8,hotel_fuel=0.45,sulfur=0.08,co2_factor=3.206),dict(id='ATLAS',name='Atlas',class_name='Grand paquebot · classe Meridian',length=330,beam=40,draft=9.2,passengers=3800,max_speed=22,ref_speed=18,ref_fuel=5.4,hotel_fuel=0.65,sulfur=0.08,co2_factor=3.206)],
    ports=[dict(id=p[0],name=p[1],country=p[2],lon=p[3],lat=p[4],depth=p[5],max_length=p[6],window_open=p[7],window_close=p[8],capacity=p[9],dwell=6,provenance='Hypothèses pédagogiques, non validées par les autorités portuaires') for p in ports],
    zones=zones,
    legs=[dict(id=f'{a}-{b}',origin=a,destination=b,distance=d,zone=z,coordinates=c,capacity=2+(i%4)) for i,(a,b,d,z,c) in enumerate(legs)],
    regulations=[dict(id='MED_ECA',name='MARPOL VI · Med SOx ECA',limit_sulfur=0.10,effective='2025-05-01',source='https://www.imo.org/en/MediaCentre/Pages/WhatsNew-2254.aspx',scope='Soufre du combustible uniquement ; équivalences et autres obligations non modélisées.')],
    weather={'calm':{'label':'Mer calme','multipliers':[0.65,0.75,0.65,0.8,0.7]},'mistral':{'label':'Épisode de mistral','multipliers':[2.6,1.7,2.2,1.15,1.3]},'storm':{'label':'Forte dégradation','multipliers':[4.0,3.0,3.3,2.4,2.6]}},
)
(ROOT/'data'/'mediterranean.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Dataset written: 2 ships, 8 ports, 13 legs, 5 weather zones.')
