"""Discrete speed / path MILP. All coefficients are precomputed constants.

Static weather, acyclic corridors, fixed dwell times, no waiting. HiGHS solves
the discretized model; no claim of a continuous/global nautical optimum.
"""
import time
from itertools import product
import numpy as np
import networkx as nx
from scipy.optimize import milp, linprog, Bounds, LinearConstraint
from .models import Scenario

SPEEDS=(14,18,22)
ZONE_ORDER=['LION','BALEAR','CORSICA','TYRRH','SICILY']
PRESETS={'balanced':('Équilibre',(.5,.3,.2)),'eco':('Éco-navigation',(.9,.05,.05)),'fast':('Priorité horaire',(.05,.9,.05)),'comfort':('Confort passagers',(.1,.1,.8))}


def coefficients(data, s):
    ship=next(v for v in data['ships'] if v['id']==s.ship)
    ports={p['id']:p for p in data['ports']}
    multipliers=dict(zip(ZONE_ORDER,data['weather'][s.weather]['multipliers']))
    zones={z['id']:dict(z,wave=round(z['wave']*multipliers[z['id']],3),wind=round(z['wind']*multipliers[z['id']],1)) for z in data['zones']}
    incompatible={p['id'] for p in data['ports'] if p['depth'] < ship['draft']+1.0 or p['max_length'] < ship['length']}
    options=[]; excluded=[]
    sulfur_limit=next(r['limit_sulfur'] for r in data['regulations'] if r['id']=='MED_ECA')
    for leg in data['legs']:
        wave=zones[leg['zone']]['wave']; reasons=[]
        if leg['origin'] in incompatible or leg['destination'] in incompatible: reasons.append('Gabarit ou marge sous quille insuffisante')
        if wave>s.max_wave: reasons.append(f'Vagues {wave:.2f} m > seuil {s.max_wave:.2f} m')
        if ship['sulfur']>sulfur_limit: reasons.append('Teneur en soufre supérieure au seuil Med ECA')
        if reasons:
            excluded.append(dict(leg=leg['id'],reasons=reasons)); continue
        for speed in SPEEDS:
            if speed>ship['max_speed']: continue
            sea_time=leg['distance']/(speed*max(.65,1-.035*wave))
            dwell=ports[leg['origin']]['dwell'] if leg['origin']!='BCN' else 0
            duration=sea_time+dwell
            fuel=sea_time*ship['ref_fuel']*(speed/ship['ref_speed'])**3*(1+.08*wave)+duration*ship['hotel_fuel']
            discomfort=sea_time*(wave/2)**2*(speed/18)**2
            options.append(dict(leg=leg['id'],origin=leg['origin'],destination=leg['destination'],speed=speed,distance=leg['distance'],sea_time=sea_time,dwell=dwell,duration=duration,fuel=fuel,cost=fuel*s.fuel_price,co2=fuel*ship['co2_factor'],discomfort=discomfort,wave=wave,zone=leg['zone']))
    return ship,ports,zones,incompatible,options,excluded


def make_model(data,s):
    ship,ports,zones,incompatible,opts,excluded=coefficients(data,s)
    ids=list(ports); n=len(opts); size=n+len(ids); arrival={p:n+i for i,p in enumerate(ids)}
    A=[]; lower=[]; upper=[]; names=[]
    def row(values,lo=-np.inf,hi=np.inf,name=''):
        a=np.zeros(size)
        for i,v in values.items(): a[i]=v
        A.append(a); lower.append(lo); upper.append(hi); names.append(name)
    for p in ids:
        balance={i:(int(o['origin']==p)-int(o['destination']==p)) for i,o in enumerate(opts)}
        val=1 if p=='BCN' else -1 if p=='TUN' else 0
        row(balance,val,val,'flow_'+p)
        row({i:1 for i,o in enumerate(opts) if o['destination']==p},hi=1,name='visit_'+p)
    row({i:1 for i,o in enumerate(opts) if o['destination']!='TUN'},lo=s.min_stops,name='min_stops')
    if s.required_port:
        row({i:1 for i,o in enumerate(opts) if o['destination']==s.required_port},1,1,'required')
    row({i:o['co2'] for i,o in enumerate(opts)},hi=s.co2_limit,name='co2')
    row({i:o['duration'] for i,o in enumerate(opts)},hi=s.deadline,name='deadline')
    row({arrival['BCN']:1},0,0,'departure')
    # Per-option M accommodates all bounded arrival differences, even short deadlines.
    for i,o in enumerate(opts):
        M=120+o['duration']
        row({arrival[o['destination']]:1,arrival[o['origin']]:-1,i:-M},lo=o['duration']-M,name='time_lower')
        row({arrival[o['destination']]:1,arrival[o['origin']]:-1,i:M},hi=o['duration']+M,name='time_upper')
    for p in ids:
        if p=='BCN': continue
        incoming={i:1 for i,o in enumerate(opts) if o['destination']==p}
        row({arrival[p]:1,**{i:-ports[p]['window_open'] for i in incoming}},lo=0,name='open_'+p)
        row({arrival[p]:1,**{i:-min(120,ports[p]['window_close']) for i in incoming}},hi=0,name='close_'+p)
    weights=np.array([s.fuel_weight,s.time_weight,s.comfort_weight]); weights/=weights.sum()
    c=np.zeros(size)
    for i,o in enumerate(opts): c[i]=weights @ np.array([o['cost']/180000,o['duration']/80,o['discomfort']/150])
    return dict(c=c,A=np.array(A),lower=np.array(lower),upper=np.array(upper),lb=np.zeros(size),ub=np.r_[np.ones(n),np.full(len(ids),120.)],integrality=np.r_[np.ones(n),np.zeros(len(ids))],opts=opts,excluded=excluded,ship=ship,ports=ports,zones=zones,incompatible=incompatible,n=n,names=names,weights=weights)


def lp_relaxation(m):
    eq=np.isfinite(m['lower']) & (m['lower']==m['upper'])
    upper=np.isfinite(m['upper']) & ~eq; lower=np.isfinite(m['lower']) & ~eq
    aub=np.concatenate([m['A'][upper],-m['A'][lower]])
    bub=np.r_[m['upper'][upper],-m['lower'][lower]]
    r=linprog(m['c'],A_ub=aub,b_ub=bub,A_eq=m['A'][eq],b_eq=m['upper'][eq],bounds=list(zip(m['lb'],m['ub'])),method='highs-ds')
    if not r.success: return dict(status='unavailable')
    upper_names=np.array(m['names'])[upper].tolist()
    dual=float(r.ineqlin.marginals[upper_names.index('deadline')])
    return dict(status='optimal',objective=float(r.fun),deadline_dual=dual,iterations=int(r.nit),fractional_variables=int(sum(1e-7<x<1-1e-7 for x in r.x[:m['n']])))


def solve(data,s,with_lp=True):
    start=time.perf_counter(); m=make_model(data,s)
    result=milp(m['c'],integrality=m['integrality'],bounds=Bounds(m['lb'],m['ub']),constraints=LinearConstraint(m['A'],m['lower'],m['upper']),options={'time_limit':15,'mip_rel_gap':0.000001})
    base=dict(scenario=s.model_dump(),excluded=m['excluded'],incompatible_ports=sorted(m['incompatible']),weather=list(m['zones'].values()),solver='HiGHS / SciPy MILP',elapsed_ms=round((time.perf_counter()-start)*1000,1),binary_variables=m['n'],constraints=len(m['A']),weights=m['weights'].tolist())
    if result.x is None:
        return dict(base,status='infeasible' if result.status==2 else 'solver_error',message='Aucun itinéraire réalisable sous ces contraintes.' if result.status==2 else 'Le solveur ne fournit pas de solution exploitable.',suggestions=['Augmenter la durée maximale ou le plafond de CO₂.','Vérifier les escales imposées et le gabarit du navire.','Comparer une autre situation météo ; ne pas relever un seuil réel de sécurité sans validation.'])
    selected=[o for i,o in enumerate(m['opts']) if result.x[i]>.5]
    path=[]; current='BCN'; elapsed=0
    while current!='TUN':
        leg=next((o for o in selected if o['origin']==current),None)
        if leg is None or len(path)>len(data['ports']): raise RuntimeError('Solution de flot invalide.')
        path.append(dict(leg,departure=elapsed+leg['dwell'],arrival=elapsed+leg['duration']))
        elapsed+=leg['duration']; current=leg['destination']
    totals={k:sum(o[k] for o in path) for k in ('distance','duration','sea_time','fuel','cost','co2','discomfort')}
    totals['comfort']=100/(1+totals['discomfort']/max(totals['sea_time'],1))
    totals['stops']=len(path)-1; totals['margin']=s.deadline-totals['duration']
    lp=lp_relaxation(m) if with_lp else None
    if lp and lp['status']=='optimal': lp['gap_percent']=max(0,100*(result.fun-lp['objective'])/max(abs(result.fun),1e-9))
    return dict(base,status='optimal' if result.status==0 else 'feasible',objective=float(result.fun),mip_gap=float(getattr(result,'mip_gap',0) or 0),path=path,ports=['BCN']+[p['destination'] for p in path],totals=totals,lp=lp)


def compare(data,s):
    results=[]
    for key,(label,weights) in PRESETS.items():
        candidate=s.model_copy(update=dict(zip(['fuel_weight','time_weight','comfort_weight'],weights)))
        r=solve(data,candidate,with_lp=False); r.update(id=key,label=label); results.append(r)
    for r in results:
        r['nondominated']=r['status'] in ('optimal','feasible') and not any(
            q is not r and q['status'] in ('optimal','feasible') and
            all(q['totals'][k]<=r['totals'][k]+1e-6 for k in ('cost','duration','discomfort')) and
            any(q['totals'][k]<r['totals'][k]-1e-6 for k in ('cost','duration','discomfort')) for q in results)
    return results


def sensitivity(data,s):
    results=[]
    for deadline in sorted(set([max(20,s.deadline-18),max(20,s.deadline-9),s.deadline,min(120,s.deadline+9),min(120,s.deadline+18)])):
        r=solve(data,s.model_copy(update={'deadline':deadline}),with_lp=False)
        results.append(dict(deadline=deadline,status=r['status'],objective=r.get('objective'),totals=r.get('totals'),ports=r.get('ports')))
    return results


def graph_algorithms(data,s):
    _,_,_,_,opts,_=coefficients(data,s)
    allowed={o['leg'] for o in opts}; g=nx.DiGraph(); g.add_nodes_from(p['id'] for p in data['ports'])
    for l in data['legs']:
        if l['id'] in allowed: g.add_edge(l['origin'],l['destination'],weight=l['distance'],capacity=l['capacity'])
    try: shortest=nx.shortest_path(g,'BCN','TUN',weight='weight'); distance=nx.path_weight(g,shortest,'weight')
    except nx.NetworkXNoPath: shortest=[]; distance=None
    value,flows=nx.maximum_flow(g,'BCN','TUN',flow_func=nx.algorithms.flow.edmonds_karp)
    cut,(left,right)=nx.minimum_cut(g,'BCN','TUN',flow_func=nx.algorithms.flow.edmonds_karp)
    return dict(bfs=list(nx.bfs_tree(g,'BCN')),dfs=list(nx.dfs_preorder_nodes(g,'BCN')),shortest=shortest,distance=distance,max_flow=value,min_cut=cut,cut_edges=[dict(origin=a,destination=b,capacity=d['capacity']) for a,b,d in g.edges(data=True) if a in left and b in right],flows=[dict(origin=a,destination=b,value=v) for a,edges in flows.items() for b,v in edges.items() if v],note='Flot pédagogique de créneaux par jour sur les corridors filtrés. Il ne calcule pas la route du paquebot. Dijkstra ignore horaires, nombre d’escales et plafond CO₂.')


def enumerate_reference(data,s):
    """Independent small-instance oracle used by tests, not the UI solver."""
    _,ports,_,_,opts,_=coefficients(data,s)
    g=nx.DiGraph(); g.add_nodes_from(ports)
    by_edge={}
    for o in opts:
        edge=(o['origin'],o['destination']); g.add_edge(*edge); by_edge.setdefault(edge,[]).append(o)
    best=float('inf'); best_path=None
    weights=np.array([s.fuel_weight,s.time_weight,s.comfort_weight]); weights/=weights.sum()
    for path in nx.all_simple_paths(g,'BCN','TUN'):
        if len(path)-2<s.min_stops or (s.required_port and s.required_port not in path): continue
        for choice in product(*(by_edge[(a,b)] for a,b in zip(path,path[1:]))):
            t=0; valid=True
            for o in choice:
                t+=o['duration']; p=ports[o['destination']]
                if not p['window_open']-1e-7<=t<=p['window_close']+1e-7: valid=False; break
            if not valid or t>s.deadline+1e-7 or sum(o['co2'] for o in choice)>s.co2_limit+1e-7: continue
            objective=sum(weights@np.array([o['cost']/180000,o['duration']/80,o['discomfort']/150]) for o in choice)
            if objective<best: best=objective; best_path=choice
    return best,best_path
