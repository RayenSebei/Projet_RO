"""Save computed experiments, not hand-entered headline numbers."""
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.repository import fixture
from app.models import Scenario
from app.optimizer import solve,compare,sensitivity,graph_algorithms

data=fixture(); s=Scenario()
results=dict(dataset_version=data['version'],synthetic=True,baseline=solve(data,s),strategies=compare(data,s),sensitivity=sensitivity(data,s),algorithms=graph_algorithms(data,s),cases={
    'rough_weather':solve(data,Scenario(weather='storm')),
    'larger_ship':solve(data,Scenario(ship='ATLAS',deadline=100)),
    'impossible_wave_threshold':solve(data,Scenario(weather='storm',max_wave=.5)),
    'mandatory_marseille':solve(data,Scenario(required_port='MRS',deadline=100)),
})
(ROOT/'docs'/'benchmark.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
for r in results['strategies']:
    print(r['label'],r['status'],r.get('ports'),round(r.get('totals',{}).get('fuel',0),2),round(r.get('totals',{}).get('duration',0),2))
