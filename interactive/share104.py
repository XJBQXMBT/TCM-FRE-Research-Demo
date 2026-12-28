"""Join only direct, exact-current vomiting after both projections independently qualify it."""
from hashlib import sha256
from pathlib import Path

R379='bulk-xu029-song379-r379_1'
R104='104'
KEY='actual_vomiting'
PINS=('7d7409659c1975263799d5b14e649ed916a99a0fefba5eaaa2ee5ad387178882',
      'c88b73a82265ae1672fa06109db246d9933dadf10a34b418a337d54aa95326c5',
      '42a443c657024dcad60400e18613f23c8768ff5ce23bcae0314e4b7df5a98bf1')

def consolidate104(card,qs,m,rules,adapter):
    same=[q for q in qs if q['key']==KEY]
    if len(same)!=2 or {q['_route'] for q in same}!={R104,R379}:return qs
    a=next(q for q in same if q['_route']==R379)
    b=next(q for q in same if q['_route']==R104)
    p=Path(adapter.__file__)
    if p.name!='public104.py' or tuple(sha256(x.read_bytes()).hexdigest() for x in (Path(m.__file__),p))!=PINS[:2]:return qs
    rr=[r for r in rules if 'bulk-'+r['id']==R379]
    if len(rr)!=1 or m.canonical(rr[0])!=PINS[2]:return qs
    [r]=rr
    [s]=[z for z in r['slots'] if z['key']==KEY]
    f=card['frame']; hint='冻结宋本 §104 C3 L105 [76,86)'
    if (a['text'],a.get('phase'),a.get('role',a.get('evidence_role')),a.get('witness'),a.get('assessment'),a.get('value'),a.get('reason'))!=(s['ask'],'CURRENT',s['role'],s['span'],f['assessment'],'direct_observation','missing'):return qs
    if b['_source']!=hint or b['text']!=adapter.N.FACTS[KEY][3] or a['_source']!=m.source_locator(r['source']):return qs
    if a['affects_routes']!=[dict(route=R379,source=a['_source'],span=s['span'])] or b['affects_routes']!=[dict(route=R104,source=hint,span=None)]:return qs
    plan=adapter.prepare_public(card)
    if plan['public_scope']['ambiguous']:return qs
    pb=plan['packet'];pa,_=m.declared(r,card)
    sca,scb=(dict(p['scope']) for p in (pa,pb))
    if sca.pop('registry')!='xu113-scoped-research-v1' or scb.pop('registry')!='synthetic-Song104-relative-only' or sca!=scb:return qs
    [slot]=[s for s in pb['rules'][0]['slots'] if s['id']==KEY]
    if (slot['role'],slot['time'],slot['source']['quote'])!=('same_assessment_observation','current_observation_at_selected_review','嘔'):return qs
    ea={(e['id'],e['state']) for e in pa['evidence'] if e['slot']==KEY}
    eb={(z['source_receipt_ids'][0],z['projected']['state']) for z in plan['audit']['trace'] if z['projected']['slot']==KEY
        and z['classification']=='retained_original_polarity' and len(z['source_receipt_ids'])==1}
    if ea!=eb:return qs
    shared=dict(adapter='Song104-379-exact-current',native_slot=KEY,scope=sca,value='direct_observation',
                anchors=[dict(clause=379,**s['span']),dict(clause=104,**slot['source'])])
    return [dict(q,affects_routes=a['affects_routes']+b['affects_routes'],shared_gate=shared) if q is a else q for q in qs if q is not b]

def require_direct(q,x):
    scope=q['shared_gate']['scope']
    if x.get('assessment')!=scope['assessment'] or x.get('at')!=scope['at'] or 'ref' not in x or x['ref'] is not None or x.get('value')!='direct_observation':
        raise ValueError('只接受所选复查时点的实际呕吐证据；欲呕、早前记录或事件转述不可代填')
    if type(x.get('visible')) is not int or not scope['at']<=x['visible']<=scope['cutoff']:
        raise ValueError('证据不在本次复查的可见截点内')
