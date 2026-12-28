"""§311/313 share two exact present facts, never the earlier phase argument."""
from hashlib import sha256
from pathlib import Path
from share2327 import require_current_record

RNA='bulk-xu113-103-song-313-scope-v1'
RNB='XU113-105-historical-adapter-v1'
KEYS={'independent_shaoyin_context':('少陰病','少陰病','independent_assessment_context'),
      'throat_pain_now':('咽中痛','咽痛','observed_present')}
PINS=('7d7409659c1975263799d5b14e649ed916a99a0fefba5eaaa2ee5ad387178882',
      '47073983caf5a39c74219f4429d74e05f3b48d5b5cd492c6d1a0d6cbb7b85d58',
      'ed1c666aa7680ba2731f0d86607030027223e5222a120baa9a0720e94f26a0d3')

def consolidate311(card,qs,m,rules,adapter):
    a=[q for q in qs if q['_route']==RNA];b=[q for q in qs if q['_route']==RNB]
    if len(a)!=1 or len(b)!=1:return qs
    [a],[b]=a,b
    key=a['key']
    if key!=b['key'] or key not in KEYS or sum(q['key']==key for q in qs)!=2:return qs
    if a.get('phase')!='CURRENT' or a.get('reason')!='missing' or a.get('value') is not None:return qs
    p=Path(adapter.__file__)
    if p.name!='hist085.py' or tuple(sha256(x.read_bytes()).hexdigest() for x in (Path(m.__file__),p))!=PINS[:2]:return qs
    rr=[r for r in rules if 'bulk-'+r['id']==RNA]
    if len(rr)!=1 or m.canonical(rr[0])!=PINS[2]:return qs
    [r]=rr
    [x]=[s for s in r['slots'] if s['key']==key]
    [y]=[s for s in adapter.D['XU113-105']['slots'] if s[0]==key]
    if (x['span']['quote'],y[1],x['role'])!=KEYS[key] or (x['value'],y[3],y[4])!=(None,'CURRENT',None):return qs
    f=card['frame']
    if (x['ask'],f['assessment'],x['role'],x['span'])!=(a['text'],a['assessment'],a['evidence_role'],a['witness']) or y[2]!=b['text']:return qs
    pp=adapter.prepare_public(card,'XU113-105')
    if len(pp['packets'])!=1 or any(pp['ambiguous']) or pp['bindings']!=[b.get('binding')]:return qs
    if b['binding']!=dict(assessment=f['assessment'],historical_event=b['binding'].get('historical_event')) or b['binding']['historical_event'] is None:return qs
    if any(q['_source']!=m.source_locator(source) or q['affects_routes']!=[dict(route=q['_route'],source=q['_source'],span=sp)]
           for q,source,sp in ((a,r['source'],x['span']),(b,pp['source'],None))):return qs
    pa,ta=m.declared(r,card); [pb]=pp['packets']
    sca,scb=(dict(p['scope']) for p in (pa,pb))
    if sca.pop('registry')!='xu113-scoped-research-v1' or scb.pop('registry')!='synthetic-research-history' or sca!=scb:return qs
    [slot]=[s for s in pb['rules'][0]['slots'] if s['id']==key]
    if (slot['role'],slot['time'],slot['source']['quote'])!=('validated_current','selected_current_assessment',y[1]):return qs
    if ([e['id'] for e in pa['evidence'] if e['slot']==key] != [e['id'] for e in pb['evidence'] if e['slot']==key]
        or any(ta[i]!=pp['raw'][0][i] for i in [e['id'] for e in pa['evidence'] if e['slot']==key])):return qs
    shared=dict(adapter='Song311-313-current',native_slot=key,scope=sca,
                anchors=[dict(clause=313,**x['span']),dict(clause=311,**slot['source'])],separate_history=b['binding'])
    return [dict(q,affects_routes=a['affects_routes']+b['affects_routes'],shared_gate=shared) if q is a else q for q in qs if q is not b]
