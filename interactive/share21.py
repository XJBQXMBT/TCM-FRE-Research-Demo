"""Coalesce only Song §22's documented inheritances from §21."""
from pathlib import Path
from hashlib import sha256

PAIR=('xu113-004-r21_1','xu113-005-r22_1-inherits-21')
PINS=(
 ('public_after_events.py','05726042d214f0da5aeb813a67478a1e475cc0b0a6a6f61e3ba334dbe3732eb7','batch-after-events.json','0aaf328a18647a202b8ca8868f6080cea6b5e218617cd631e3dcb8f6628f463c'),
 ('public_early_additional.py','162d09b3f6e82882e2f7105cf838a60a7224a2f8a9121780b416234390d8be5c','additional-sources.json','48f3e58e73b133af753dffeb137868ae7314517340f78eab1bbc594a53c1ecb7'))

def consolidate21(card,qs,first,second):
    pair=[q for q in qs if q['_route'] in PAIR]
    if len(pair)!=2 or {q['_route'] for q in pair}!=set(PAIR):
        return qs
    aa,bb=(next(q for q in pair if q['_route']==route) for route in PAIR)
    key=aa['key']
    if bb['key']!=key or sum(q['key']==key for q in qs)!=2:
        return qs
    if any(aa.get(k)!=bb.get(k) for k in ('phase','reason','binding','permitted_values','exact_value')):
        return qs
    projections=[]
    for adapter,(name,h,spec,h2),q,route,clause in zip((first,second),PINS,(aa,bb),PAIR,(21,22),strict=True):
        p=Path(adapter.__file__)
        if p.name!=name or sha256(p.read_bytes()).hexdigest()!=h or sha256((p.parent/spec).read_bytes()).hexdigest()!=h2:
            return qs
        prep=adapter.prepare_public(card)
        rows=[(p,a) for p,a in zip(prep['packets'],prep['audits'],strict=True) if a['spec']['id']==route]
        if len(rows)!=1:
            return qs
        [(packet,audit)]=rows
        rule=audit['spec']; s0=rule['source']; source={k:v for k,v in s0.items() if k!='quote'}
        slots=[s for s in rule['slots'] if s['key']==key]
        if len(slots)!=1:
            return qs
        [s]=slots
        if source!=q['_source'] or s0['clause']!=clause or s['ask']!=q['text'] or s['phase']!=q.get('phase'):
            return qs
        if q['affects_routes']!=[{'route':route,'source':source,'span':None}]:
            return qs
        bind={k:audit[k] for k in ('prior_event','eligible_event_ids')}
        if bind!=q.get('binding') or s.get('value') is not None or s.get('choices') or s.get('value_rule') is not None or s.get('negative_needed'):
            return qs
        scope=dict(packet['scope'])
        if scope.pop('registry')!=('xu113-historical-research' if clause==21 else 'xu113-additional-research'):
            return qs
        witness=[e['raw_record'] for e in audit['trace'] if e['projected']['slot']==key]
        projections.append((scope,witness,audit['ambiguity'],audit['ambiguousrole'],s))
    left,right=projections
    sa,sb=left[-1],right[-1]
    origin=dict(clause=21,line=22,column='C3',**sa['span'])
    if sb.get('actual_origin')!=origin or sb['span']!={'start':0,'end':1,'quote':'若'} or left[:-1]!=right[:-1]:
        return qs
    shared=dict(adapter='Song21-22-inherited',native_slot=key,source_anchor=origin,scope=left[0])
    top,other=pair
    return [dict(q,affects_routes=aa['affects_routes']+bb['affects_routes'],shared_gate=shared) if q is top else q for q in qs if q is not other]
