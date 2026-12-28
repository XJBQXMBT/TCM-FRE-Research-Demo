import argparse,importlib.util,json,sys
from pathlib import Path
from collections import Counter
from uuid import uuid4
from reasons import route_reason
from share76 import consolidate
from share174 import consolidate174
from share21 import consolidate21
from share2327 import consolidate2327,require_current_record
from share29 import consolidate29,require_prefix_record
from share311 import consolidate311
from share104 import consolidate104,require_direct
def load(path):
 s=importlib.util.spec_from_file_location('hybrid_frozen',path/'audit113.py')
 m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def evaluate(m,graph,card,lean,registry):
 c,r,old,t=registry
 [out]=m.batch([card],r,c,lean,True,True,old,t)
 for row in out['results']:
  why=route_reason(row,card)
  if why is not None:row['explanation']=why
  row.pop('source_trace',None)
 adapter=next((mod for label,mode,mod in t if label=='g076'),None)
 if adapter is not None:out['pending_questions']=consolidate(card,out['pending_questions'],adapter)

 adapter=next((mod for label,mode,mod in t if label=='last'),None)
 if adapter is not None:out['pending_questions']=consolidate174(card,out['pending_questions'],adapter)

 e={label:mod for label,_,mod in t if label in ('early','early_additional')}
 if len(e)==2:out['pending_questions']=consolidate21(card,out['pending_questions'],e['early'],e['early_additional'])

 a23=next((mod for label,_,mod in t if label=='early023'),None)
 if a23 is not None:out['pending_questions']=consolidate2327(card,out['pending_questions'],m,r,a23)

 if any(q['_route'] in ('r29_2','r29_4') for q in out['pending_questions']):
  out['pending_questions']=consolidate29(card,out['pending_questions'],old.external_modules()['029'])

 a311=next((mod for label,_,mod in t if label=='last'),None)
 if a311 is not None:out['pending_questions']=consolidate311(card,out['pending_questions'],m,r,a311)

 if any(q['_route']=='104' and q['key']=='actual_vomiting' for q in out['pending_questions']):
  out['pending_questions']=consolidate104(card,out['pending_questions'],m,r,old.external_modules()['104'])
 return out
def printout(out,issued):
 for r in out['results']:
  why={'N':'本路关闭','U':'缺证待补','C':'须澄清','X':'读法限制','Y':'达到文献条件','documentary':'仅文献出口'}.get(r['state'],r['status'])
  print(r['route'],why,r.get('candidate') or r.get('documentary_outlet') or '')
  if r.get('explanation'):
   z=r['explanation'];print(f"  第{z['clause']}条：{z['text']}")
 for i,op in issued.items():
  q=op['question']
  scope={k:q[k] for k in ('phase','assessment','binding','value','evidence_role','shared_gate') if k in q}
  print(i,' / '.join(z['route'] for z in q['affects_routes']),q['text'],json.dumps(scope,ensure_ascii=False), '(同键异域，暂不接答案)' if op['ambiguous'] else '')
def issue(card,out,session):
 qs=out['pending_questions']
 counts=Counter(q['key'] for q in qs)
 return {f'{session}.{len(card["records"])}.{i}':dict(question=q,ambiguous=counts[q['key']]>1) for i,q in enumerate(qs,1)}
def admit(m,card,issued,cmd):
 h,record=cmd.split(maxsplit=1)
 if h not in issued:raise ValueError('问号不是本轮签发，或已过期')
 op=issued[h];q=op['question']
 if op['ambiguous']:raise ValueError('本轮有同键但不同作用域的问题，暂不收证')
 x=json.loads(record,object_pairs_hook=m.unique,parse_constant=m.bad)
 if type(x) is not dict or x.get('key')!=q['key']:raise ValueError('回答和所选问题的事实键不符')
 f=card['frame']
 if (x.get('case'),x.get('course'))!=(f['case'],f['course']):raise ValueError('证件不属于本次对象和病程')
 if x.get('id') in {r.get('id') for r in card['records']}:raise ValueError('不能重复提交同一证件ID')
 if q.get('phase')=='CURRENT' and q.get('assessment') is not None:
  if x.get('assessment')!=q['assessment']:raise ValueError('证件不属于本题指定的评估')
  if q['assessment']==f['assessment'] and x.get('at')!=f['at']:raise ValueError('证件不是该次评估时点')
 if q.get('shared_gate',{}).get('adapter') in ('Song23-27-current','Song311-313-current'):require_current_record(q,x)
 if q.get('shared_gate',{}).get('adapter')=='Song29-prefix':require_prefix_record(q,x,f)
 if q.get('shared_gate',{}).get('adapter')=='Song104-379-exact-current':require_direct(q,x)
 return dict(card,records=[*card['records'],x])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('graph',type=Path);p.add_argument('card',type=Path);p.add_argument('--lean');p.add_argument('--json',action='store_true')
 a=p.parse_args();m=load(a.graph);card=m.read(a.card)
 if card.get('records')!=[]:p.error('从无预填记录的合成观察卡起步')
 c=m.catalogue(); registry=(c,m.ruleset([a.graph/'rules'],c),m.old15(),m.temporal_registrations())
 session=uuid4().hex[:12]
 try:
  while True:
   out=evaluate(m,a.graph,card,a.lean,registry)
   issued=issue(card,out,session)
   if a.json:print(json.dumps(dict(out,issued=issued),ensure_ascii=False),flush=True)
   else:printout(out,issued)
   if not out['pending_questions']:break
   if not a.json:print('输入 本轮完整问号 + 一条合成证据 JSON；回车暂止，未记不写成否定。',flush=True)
   line=sys.stdin.readline().strip()
   if not line:break
   card=admit(m,card,issued,line)
 except (ValueError,KeyError,TypeError,RuntimeError,OSError) as e:print(str(e),file=sys.stderr);sys.exit(2)







