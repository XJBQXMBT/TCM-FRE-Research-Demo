from v1_cohort import sessions
from v1_live import e,rs,cat,shutil
cases=[]
meta=[]
for i,route,indices in [(405,"393",[1,2,3]),(414,"149",[1,4]),(418,"159",[1,4,6]),
                         (429,"034",[1]),(438,"315",[2,3,6]),(444,"025",[0,4,5,6,7])]:
    s=sessions[i][1]
    a=[r for r in s["answers"] if r]
    def add(index,kind,records):
        cases.append(dict(s["initial"],records=records))
        meta.append((route,index,kind,a[index]["key"]))
    add(0,"base",a)
    for j in indices:
        add(j,"omit",a[:j]+a[j+1:])
        field="ref" if a[j]["ref"] else "assessment"
        add(j,"swap",a[:j]+[dict(a[j],**{field:"foreign"})]+a[j+1:])
    if i==438:
        add(2,"replace_record_id",a[:2]+[dict(a[2],id="new-treatment")]+a[3:])
    if i==444:
        add(0,"ambiguous_groups",[dict(r,ref="other-group") if r["key"]=="current_group_malaria_like" else r for r in a[1:]])
frames=e.batch(cases,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
errors=[]
for (route,j,kind,k),f in zip(meta,frames,strict=True):
    row,=[r for r in f["results"] if r["route"]==route]
    want="Y" if kind=="base" else ("X" if k=="post_purge_epigastric_hard" else "U")
    # §25 selectGroup derives the unique hint. §315 refers to the treatment record ID.
    if (route,j,kind) in {("025",0,"omit"),("315",2,"swap")}:want="Y"
    if row["state"]!=want or bool(row.get("candidate"))!=(want=="Y"):
        errors.append((route,j,kind,k,row["state"]))
print("replays",len(frames),"discrepancies",errors)
assert len(frames)==42 and not errors

from v1_cohort import INDICES,sessions
from v1_live import start_args,e,rs,cat,shutil
from p2_offer import documentary_links
from collections import Counter
from copy import deepcopy
cards=[]
for i in INDICES:
 sid,s=sessions[i]
 if not any(a and a['key'] in ('honey_text','pig_heading','pig_material') for a in s['answers']):continue
 for n,a in enumerate(s['answers']):
  if a:cards.append(dict(s['initial'],records=[b for b in s['answers'][:n+1] if b]))
runs=e.batch(cards,rs,cat,shutil.which('lean'),True,True,e.old15(),e.temporal_registrations())
counts=Counter()
for c,f in zip(cards,runs):
 rows=[r for r in f['results'] if r['route']=='233']
 if len(rows)!=2:continue
 r=c['records'][-1]
 links=documentary_links(rows,r,c)
 assert links==documentary_links(rows[::-1],r,c)
 counts[len(links)]+=1
 for row in rows:
  wrong=deepcopy(rows)
  target=wrong[rows.index(row)]
  lanes=target['source_trace']['outlets']
  lanes[0]['endpoint_id']='foreign'
  try:documentary_links(wrong,r,c)
  except ValueError:pass
  else:raise AssertionError('wrong endpoint accepted')
 if links:
  wrong=deepcopy(rows)
  for x in wrong:
   for lane in x['source_trace']['outlets']:
    if lane['endpoint_id'] in links:lane['receipt_ids'][r['key']]=['wrong']
  try:documentary_links(wrong,r,c)
  except ValueError:pass
  else:raise AssertionError('wrong receipt accepted')
assert counts=={0:5,1:4}
print('documentary multi-row, linked counts',counts)

for c,f in zip(cards,runs):
 rows=[r for r in f['results'] if r['route']=='233']
 if len(rows)!=2:continue
 wrong=deepcopy(rows)
 for row in {id(x["source_trace"]["outlets"]): x for x in wrong}.values():
  a,b=row['source_trace']['outlets']
  a['endpoint_id'],b['endpoint_id']=b['endpoint_id'],a['endpoint_id']
 assert wrong!=rows
 try:documentary_links(wrong,c['records'][-1],c)
 except ValueError:continue
 raise AssertionError(('swapped identity accepted', [(r['status'],(r.get('next') or {}).get('key')) for r in wrong]))

from p2_snapshot import SELECTORS233
checked=Counter()
for c,f in zip(cards,runs):
 rows=[r for r in f['results'] if r['route']=='233']
 if len(rows)!=2:continue
 for lane in rows[0]['source_trace']['outlets']:
  if not lane.get('next'):continue
  key=lane['next']['key']
  for field in ('anchors','treated','named_formula'):
   wrong=deepcopy(rows)
   target,=[x for x in wrong[0]['source_trace']['outlets'] if x['endpoint_id']==lane['endpoint_id']]
   if field=='anchors':
    target[field]=[a for a in target[field] if a['location']!=SELECTORS233[key]]
   else:target[field]=True
   assert wrong!=rows
   try:documentary_links(wrong,c['records'][-1],c)
   except ValueError:checked[key,field]+=1
   else:raise AssertionError((key,field))
assert len(checked)==9
print('pending selector and role challenges refused',sum(checked.values()))

from p2_offer import pending233
singles=Counter()
for c,f in zip(cards,runs):
 rows=[r for r in f['results'] if r['route']=='233']
 if len(rows)!=1:continue
 row,=rows
 assert pending233(row,c)[row['next']['key']]=='U'
 for case in ('premature','selector','answered','changed','negative','conflict'):
  wrong=deepcopy(row)
  trace=wrong['source_trace']
  if case=='premature':wrong['documentary_outlet']='foreign'
  if case=='selector':trace['next']=wrong['next']=dict(row['next'],key='pig_heading')
  if case=='answered':trace['next']=wrong['next']=dict(row['next'],key='yangming')
  if case=='changed':wrong['next']=dict(row['next'],text='foreign')
  if case in ('negative','conflict'):trace['states'][row['next']['key']]='N' if case=='negative' else 'C'
  try:pending233(wrong,c)
  except ValueError:singles[case]+=1
  else:raise AssertionError(case)
assert len(singles)==6 and set(singles.values())=={15}
print('common pending 233 controls',singles)

from p2_offer import following,digest
guards=Counter()
for c,f in zip(cards,runs):
 rows=[r for r in f['results'] if r['route']=='233']
 if len(rows)!=1:continue
 row,=rows
 rec=c['records'][-1]
 report=dict(record_digest=digest(rec),record_id=rec['id'],assessment_frame=c['frame'],
             questions=[dict(route='233',source=e.source_locator(row['source']),scope='probe')])
 assert following(c,f,rec,report)[0]['gap']=='state_only'
 for case in ('outlets','duplicate','status'):
  wrong=deepcopy(row)
  if case=='outlets':wrong['source_trace']['outlets']=[dict(endpoint_id='foreign')]
  if case=='status':wrong['status']='complete'
  try:following(c,dict(results=[wrong]*(2 if case=='duplicate' else 1)),rec,report)
  except ValueError:guards[case]+=1
  else:raise AssertionError(case)
assert guards==dict(outlets=15,duplicate=15,status=15)
print('following 233 guards',guards)

from p2_offer import condition76
from p2_scoped_refs import references
cards=[]
for i in INDICES:
 s=sessions[i][1]
 if any(a and a['key']=='actual_sweating_procedure' for a in s['answers']):
  cards.extend(dict(s['initial'],records=[b for b in s['answers'][:n+1] if b]) for n,a in enumerate(s['answers']) if a)
runs=e.batch(cards,rs,cat,shutil.which('lean'),True,True,e.old15(),e.temporal_registrations())
local=Counter()
for card,frame in zip(cards,runs,strict=True):
 for row in frame['results']:
  if row['route'] not in ('r76_5','r76_7','r76_8'):continue
  rec=card['records'][-1]
  if rec['id'] in references(row):continue
  found=condition76(row,rec,card)
  if not found:continue
  local[found['kind']]+=1
  for changes in [dict(course='foreign'),dict(visible=card['frame']['cutoff']+1),
                  dict(id='foreign'),dict(value='foreign'),dict(state='N' if rec['state']=='Y' else 'Y')]:
   assert condition76(row,dict(rec,**changes),card) is None
print('76 local records outside derived references, all frame rows',local)
assert local==dict(event_without_relation=63,local_observation=8)
