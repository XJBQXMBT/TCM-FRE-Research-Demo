"""Four aligned current facts; no change to either independent native route."""
from pathlib import Path
from hashlib import sha256

R27='bulk-xu113-013-r27_3'
R23='xu113-011-r23_7-both-readings'
COMMON={'taiyang_context':'太陽病','actual_fever':'發熱','actual_cold_aversion':'惡寒','more_heat_than_cold':'熱多寒少'}
PINS=('7d7409659c1975263799d5b14e649ed916a99a0fefba5eaaa2ee5ad387178882',
      'bb4fb51471981801568786691b86012f072ff3c8d86882c3a46fe93d38de4a36',
      '4579ead2b74dbaa6d3f8ad621eef5a6aadc388fdfb324a11b1bfb94aa3939bc4',
      '88da36cda5c8b764161f6765cfd6ae98b56dee9830b166213423836a8f46450e')

def consolidate2327(card,qs,m,rules,adapter):
    a=[q for q in qs if q['_route']==R27]
    b=[q for q in qs if q['_route']==R23]
    if len(a)!=1 or len(b)!=1:
        return qs
    [a],[b]=a,b
    key=a['key']
    if key!=b['key'] or key not in COMMON or sum(q['key']==key for q in qs)!=2:
        return qs
    if a.get('phase')!='CURRENT' or b.get('phase')!='CURRENT' or a.get('reason')!=b.get('reason'):
        return qs
    p=Path(adapter.__file__)
    if p.name!='public023.py' or tuple(sha256(x.read_bytes()).hexdigest() for x in (Path(m.__file__),p,p.with_name('source023.json')))!=PINS[:3]:
        return qs
    rs=[r for r in rules if 'bulk-'+r['id']==R27]
    if len(rs)!=1 or m.canonical(rs[0])!=PINS[3]:
        return qs
    [r]=rs
    [sa]=[s for s in r['slots'] if s['key']==key]
    [sb]=[s for s in adapter.M['slots'] if s['key']==key]
    if sa['span']['quote']!=sb['span']['quote'] or sa['span']['quote']!=COMMON[key] or sa['value'] is not None or sb.get('value') is not None or sb.get('neg') or sb.get('kind'):
        return qs
    f=card['frame']
    if (sa['ask'],sa['role'],f['assessment'],sa['span'])!=(a['text'],a['evidence_role'],a['assessment'],a['witness']) or sb['ask']!=b['text'] or a['value'] is not None:
        return qs
    if any(q['_source']!=m.source_locator(source) or q['affects_routes']!=[dict(route=route,source=q['_source'],span=sp)]
           for q,source,route,sp in ((a,r['source'],R27,sa['span']),(b,adapter.M['source'],R23,None))):
        return qs
    pp=adapter.prepare_public(card)
    if len(pp['packets'])!=1:
        return qs
    [pb],[ab]=pp['packets'],pp['audits']
    if ab['binding']!=b.get('binding') or ab['disputes']:
        return qs
    pa,ta=m.declared(r,card)
    sca,scb=(dict(p['scope']) for p in (pa,pb))
    if sca.pop('registry')!='xu113-scoped-research-v1' or scb.pop('registry')!='xu113-023-witnessed-day-research' or sca!=scb:
        return qs
    wa={(e['id'],e['state']) for e in pa['evidence'] if e['slot']==key}
    wb={(z['record']['id'],z['record']['state']) for z in ab['proof'] if z['projected']['slot']==key and z['role']=='exact_original_observation'}
    if wa!=wb or any((p['record']['id'],p['record']['state']) in wb and p['record']!=ta[p['record']['id']] for p in ab['proof'] if p['projected']['slot']==key):
        return qs
    shared=dict(adapter='Song23-27-current',native_slot=key,scope=sca,
                anchors=[dict(clause=27,**sa['span']),dict(clause=23,**sb['span'])])
    return [dict(q,affects_routes=a['affects_routes']+b['affects_routes'],shared_gate=shared) if q is a else q for q in qs if q is not b]

def require_current_record(q,x):
    sc=q['shared_gate']['scope']
    if (x.get('assessment'),x.get('at'))!=(sc['assessment'],sc['at']) or 'ref' not in x or x['ref'] is not None or 'value' not in x or x['value'] is not None:
        raise ValueError('两路共问只接收所选本评的原始观察，不接历史事件/附值代填')
    if type(x.get('visible')) is not int or not sc['at']<=x['visible']<=sc['cutoff']:
        raise ValueError('两路共问不接收截点后才可见的观察')
