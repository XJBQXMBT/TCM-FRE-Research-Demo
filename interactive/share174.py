"""Share only the pinned §174 common slots, not similarly worded questions."""
import hashlib
from pathlib import Path

ADAPTER='47073983caf5a39c74219f4429d74e05f3b48d5b5cd492c6d1a0d6cbb7b85d58'
ROUTES={k+'-historical-adapter-v1':k for k in ('XU113-087','XU113-088')}

def consolidate174(card, qs, adapter):
    path=Path(adapter.__file__)
    if path.name!='hist085.py' or hashlib.sha256(path.read_bytes()).hexdigest()!=ADAPTER:
        return qs
    candidates=[q for q in qs if q['_route'] in ROUTES]
    if len(candidates)!=2 or {q['_route'] for q in candidates}!=ROUTES.keys():
        return qs
    fst,snd=candidates
    public=('key','text','binding')
    if any(fst.get(k)!=snd.get(k) for k in public) or not isinstance(fst.get('binding'),dict):
        return qs
    key=fst['key']
    if sum(q['key']==key for q in qs)!=2:
        return qs
    if key not in {s[0] for s in adapter._F174}:
        return qs
    [spec]=[s for s in adapter._F174 if s[0]==key]
    if fst['text'] not in (spec[2], '有相反证件或时点歧义：'+spec[2]):
        return qs
    scopes=[];slots=[];owners=[]
    for q in candidates:
        route=q['_route']
        plan=adapter.prepare_public(card, ROUTES[route])
        source={k:v for k,v in plan['source'].items() if k!='quote'}
        owner={'route':route,'source':source,'span':None}
        if q['_source']!=source or q['affects_routes']!=[owner]:
            return qs
        pairs=[p for p,b in zip(plan['packets'],plan['bindings'],strict=True) if b==q['binding']]
        if len(pairs)!=1:
            return qs
        [p]=pairs
        [rule]=p['rules']
        s=[z for z in rule['slots'] if z['id']==key]
        if len(s)!=1 or rule['id']!=route or rule['clause']!=174:
            return qs
        scopes.append(p['scope']);slots.append(s[0]);owners.append(owner)
    if scopes[0]!=scopes[1] or slots[0]!=slots[1]:
        return qs
    shared=dict(adapter='Song174-frozen',native_slot=key,source_anchor=slots[0]['source'],
                scope=scopes[0],phase=spec[3],value=spec[4])
    return [dict(q,affects_routes=owners,shared_gate=shared) if q is fst else q for q in qs if q is not snd]
