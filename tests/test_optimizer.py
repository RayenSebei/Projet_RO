import math
import pytest
import numpy as np
from app.repository import fixture
from app.models import Scenario
from app.optimizer import solve, enumerate_reference, compare, graph_algorithms, make_model
from app.education import linear_lab


@pytest.mark.parametrize('scenario',[
    Scenario(),
    Scenario(weather='calm',deadline=60),
    Scenario(weather='storm',max_wave=3.5),
    Scenario(required_port='MRS',deadline=100),
    Scenario(ship='ATLAS',min_stops=1,deadline=100),
    Scenario(deadline=25),
])
def test_milp_matches_independent_exhaustive_search(scenario):
    data=fixture(); r=solve(data,scenario); objective,path=enumerate_reference(data,scenario)
    if path is None:
        assert r['status']=='infeasible'
    else:
        assert r['status']=='optimal'
        assert r['objective']==pytest.approx(objective,abs=1e-7)
        assert r['lp']['objective']<=r['objective']+1e-7


def test_itinerary_respects_physical_and_temporal_constraints():
    data=fixture(); s=Scenario(required_port='AJA'); r=solve(data,s)
    ports={p['id']:p for p in data['ports']}; elapsed=0
    assert r['ports'][0]=='BCN' and r['ports'][-1]=='TUN'
    assert len(set(r['ports']))==len(r['ports'])
    for leg in r['path']:
        assert leg['speed'] in (14,18,22)
        assert leg['wave']<=s.max_wave
        elapsed+=leg['duration']
        p=ports[leg['destination']]
        assert p['window_open']-1e-6<=elapsed<=p['window_close']+1e-6
        assert leg['arrival']==pytest.approx(elapsed)
    assert r['totals']['duration']<=s.deadline+1e-6
    assert r['totals']['co2']<=s.co2_limit+1e-6
    assert r['totals']['cost']==pytest.approx(r['totals']['fuel']*s.fuel_price)
    assert r['totals']['stops']>=s.min_stops


def test_hotel_load_includes_port_stays():
    r=solve(fixture(),Scenario())
    assert r['totals']['duration']-r['totals']['sea_time']==pytest.approx(6*r['totals']['stops'])


def test_sulfur_violation_prevents_all_routes():
    d=fixture(); d['ships'][0]['sulfur']=.5
    r=solve(d,Scenario())
    assert r['status']=='infeasible'
    assert len(r['excluded'])==len(d['legs'])


def test_weather_blocks_all_routes():
    assert solve(fixture(),Scenario(weather='storm',max_wave=.5))['status']=='infeasible'


def test_incompatible_mandatory_port():
    r=solve(fixture(),Scenario(ship='ATLAS',required_port='AJA'))
    assert r['status']=='infeasible'
    assert 'AJA' in r['incompatible_ports']


def test_tight_carbon_cap():
    assert solve(fixture(),Scenario(co2_limit=50))['status']=='infeasible'


def test_no_stops_solution_and_unit_conversion():
    r=solve(fixture(),Scenario(min_stops=0,weather='calm'))
    assert r['totals']['co2']==pytest.approx(r['totals']['fuel']*3.206)
    assert 0<r['totals']['comfort']<=100


def test_deadline_relaxation_cannot_worsen_objective():
    a=solve(fixture(),Scenario(deadline=55)); b=solve(fixture(),Scenario(deadline=90))
    assert a['status']=='optimal' and b['status']=='optimal'
    assert b['objective']<=a['objective']+1e-7


def test_comparison_uses_identical_constraints():
    s=Scenario(); rows=compare(fixture(),s)
    assert len(rows)==4
    for r in rows:
        assert r['scenario']['deadline']==s.deadline
        assert r['scenario']['weather']==s.weather
    assert rows[1]['totals']['fuel']<=rows[2]['totals']['fuel']
    assert rows[2]['totals']['duration']<=rows[1]['totals']['duration']


def test_graph_max_flow_equals_min_cut_and_conserves_flow():
    r=graph_algorithms(fixture(),Scenario())
    assert r['max_flow']==r['min_cut']==sum(e['capacity'] for e in r['cut_edges'])
    for p in ['MRS','AJA','CAG','CIV','NAP','PMO']:
        assert sum(e['value'] for e in r['flows'] if e['destination']==p)==sum(e['value'] for e in r['flows'] if e['origin']==p)
    assert r['bfs'][0]=='BCN' and r['shortest'][-1]=='TUN'


@pytest.mark.parametrize('capacity',[40,70,100,140])
def test_simplex_teaching_table_matches_highs_and_strong_duality(capacity):
    r=linear_lab(capacity)
    assert r['steps'][-1]['tableau'][-1][-1]==pytest.approx(r['objective'],abs=1e-5)
    assert capacity*r['dual'][0]+80*r['dual'][1]==pytest.approx(r['objective'])
    x,y=r['solution']; assert 2*x+y<=capacity+1e-6 and x+2*y<=80+1e-6


def test_zero_weights_rejected():
    with pytest.raises(ValueError): Scenario(fuel_weight=0,time_weight=0,comfort_weight=0)


def test_weather_coefficients_independent_of_database_order():
    d=fixture(); a=solve(d,Scenario()); d['zones'].reverse(); d['ports'].reverse(); d['legs'].reverse()
    b=solve(d,Scenario()); assert a['objective']==pytest.approx(b['objective'])
