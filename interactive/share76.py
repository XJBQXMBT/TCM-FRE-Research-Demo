"""Only reuse §76's adapter-projected common antecedent, not a same-word heuristic."""
from pathlib import Path
import hashlib
ROUTES={'r76_5','r76_7','r76_8'}
COMMON={'sweat','emesis','purge','xufan','insomnia','severity'}
ADAPTER='3bc1c4724ac4e110d3d0fd60cea994a53f0dfda0553706a2ad7d5946f1e4581d'
def consolidate(card,qs,adapter):
 p=Path(adapter.__file__)
 if p.name!='public076.py' or hashlib.sha256(p.read_bytes()).hexdigest()!=ADAPTER:return qs
 groups={}
 for q in qs:groups.setdefault(q['key'],[]).append(q)
 groups={k:v for k,v in groups.items() if len(v)>1 and set(x['_route'] for x in v)<=ROUTES}
 if not groups:return qs
 project=adapter.prepare_public(card)
 pools={it['route']:it for it in project['items']}
 repl={};removed=set()
 for key,group in groups.items():
  roles=[(k,z) for k,z in project['condition'].items() if k in COMMON and z['question']['key']==key and z['state'] in ('U','C')]
  if len(roles)!=1:continue
  (role,z),=roles
  phrase=z['question']['text'] if z['state']=='U' else '先澄清同源、同程记录冲突。'+z['question']['text']
  scope=[];slots=[];owners=[]
  for q in group:
   r=q['_route'];it=pools[r]
   if q['text']!=phrase or len(q['affects_routes'])!=1 or q['_source'].get('clause')!=76 or q['affects_routes'][0]['route']!=r:break
   ret=it['packet'];rr=ret['rules'][-1]
   [s]=[x for x in rr['slots'] if x['id']==role]
   scope.append(ret['scope']);slots.append(s);owners.extend(q['affects_routes'])
  else:
   if len({x['route'] for x in owners})!=len(group) or any(x!=scope[0] for x in scope) or any(x!=slots[0] for x in slots):continue
   repl[id(group[0])]=dict(group[0],affects_routes=owners,shared_gate=dict(adapter='Song76-frozen',native_slot=role,source_anchor=slots[0]['source'],scope=scope[0]))
   removed.update(id(x) for x in group[1:])
 return [repl.get(id(x),x) for x in qs if id(x) not in removed]

