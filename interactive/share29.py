"""Share the pinned §29 prefix without equating the two selected endpoints."""
from pathlib import Path
from hashlib import sha256

PAIR=('r29_2','r29_4')
PINS={'public029.py':'ca8750e1d7b486dae7dfb7b42ac5021be0751c7ec4becb84c4cc6edb4e9ca2b8',
      'route029.py':'ccfc41b1ac4efcbb4eb95eb45cb09c85ef089047c5360722464a24a2145a9c01'}

def consolidate29(card,qs,adapter):
    both=[q for q in qs if q['_route'] in PAIR]
    if len(both)!=2 or {q['_route'] for q in both}!=set(PAIR):
        return qs
    a,b=both
    key=a['key']
    if b['key']!=key or sum(q['key']==key for q in qs)!=2 or a['text']!=b['text'] or a.get('binding')!=b.get('binding'):
        return qs
    if key not in {k for group in adapter.KEYSETS[:3] for k in group}:
        return qs
    p=Path(adapter.__file__)
    if p.name!='public029.py' or any(sha256((p.parent/n).read_bytes()).hexdigest()!=h for n,h in PINS.items()):
        return qs
    if a['text'] not in (adapter.Q[key],'先澄清相反证据：'+adapter.Q[key]):
        return qs
    plan=adapter.prepare_public(card)
    if len(plan['alternatives'])!=1:
        return qs
    [alt]=plan['alternatives']
    bindings={k:list(v) if v is not None else None for k,v in alt['bindings'].items()}
    if {k:list(v) if v is not None else None for k,v in (a.get('binding') or {}).items()}!=bindings:
        return qs
    core=alt['core']; k,role=adapter.SRC_BY_KEY[key]
    descriptions=[];owners=[]
    for q in both:
        route=q['_route']
        source={k:v for k,v in adapter.TARGET[route].items() if k!='quote'}
        owner=dict(route=route,source=source,span=None)
        if q['_source']!=source or q['affects_routes']!=[owner]:
            return qs
        hits=[(p,t) for p,t in zip(core['packets'],core['traces'],strict=True) if p['rules'][0]['id']==route]
        if len(hits)!=1:
            return qs
        [(p,t)]=hits
        ss=[s for s in p['rules'][0]['slots'] if s['id']==k and s['role']==role and s['time'] in ('pre','gui','post')]
        if len(ss)!=1:
            return qs
        [s]=ss
        sc={k:v for k,v in p['scope'].items() if k!='assessment'}
        witness=[{k:v for k,v in tr.items() if k!='projected'} for tr in t if tr['projected']['slot']==k]
        descriptions.append((s,sc,witness));owners.append(owner)
    if descriptions[0]!=descriptions[1]:
        return qs
    slot,scope,_=descriptions[0]
    shared=dict(adapter='Song29-prefix',native_slot=k,source_anchor=slot['source'],stage=slot['time'],
                anchors={k:v for k,v in bindings.items() if k in ('pre','gui','post')},scope=scope)
    return [dict(q,affects_routes=owners,shared_gate=shared) if q is a else q for q in qs if q is not b]

def require_prefix_record(q,x,frame):
    z=q['shared_gate']; pre=z['anchors']; ph=z['stage']
    if 'ref' not in x or 'value' not in x or x['value'] is not None or not x.get('assessment'):
        raise ValueError('需提供同程前段原证件，不接受带附值或空评估')
    if type(x.get('at')) is not int or type(x.get('visible')) is not int or not (0<=x['at']<=frame['at'] and x['at']<=x['visible']<=frame['cutoff']):
        raise ValueError('证件时点不在本轮可见范围')
    now=pre[ph]
    if now is not None and (x['assessment'],x['at'],x['ref'])!=tuple(now):
        raise ValueError('证件不属于已选前段评估或剂次')
    if ph=='pre':
        expected=None
    else:
        previous=pre['pre' if ph=='gui' else 'gui']
        if previous is None:
            raise ValueError('前段事件尚未有可回指证件')
        expected=previous[0]
    if x['ref']!=expected:
        raise ValueError('证件回指不属于本轮选定前段')
