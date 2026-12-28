"""Render two source-qualified native stop witnesses; no new inferences."""
def route_reason(row,card):
 st=row['state'];rt=row['route'];t=row.get('source_trace')
 basis={x['id']:x for x in card['records']}
 def out(code,clause,text,refs=()):
  return dict(code=code,clause=clause,text=text,record_ids=sorted(set(refs)))
 if rt=='r147_2-actual-distinct-chain-relative-v1' and isinstance(t,dict):
  if st=='N' and row.get('next') is None and row.get('candidate') is None:
   spec={
    'bound_sweat_purge_review':('reversed_attested_order', '这两次实际事件的独立顺序记录与「已發汗而復下之」相反。'),
    'observed_sweat_other_body_sites':('sweat_not_only_head','同次明确有其他部位汗出，反证「但頭汗出」。'),
    'actual_vomiting':('vomiting_observed','同次明确实际呕吐，反证「不嘔」。')}
   for g in t.get('goals',[]):
    k=g['key']
    if k not in spec or g['state']!=('N' if k.startswith('bound_') else 'Y'):continue
    ids=g['negativeIds'] if k.startswith('bound_') else g['positiveIds']
    refs={r for j in ids for r in t.get('provenance',{}).get(j,{}).get('original_receipt_ids',[])}
    if not ids or not all(j in t.get('provenance',{}) for j in ids) or not refs or not refs<=basis.keys():continue
    if k.startswith('bound_') and not any(basis[r]['key']=='sweating_before_purgation' and isinstance(basis[r]['value'],str) and basis[r]['value'].startswith('after|') for r in refs):continue
    code,text=spec[k]
    return out(code,147,text,refs)
  q=row.get('next') or {}
  if q.get('key')=='sweating_before_purgation' and st in ('C','U'):
   g=t.get('states',{}).get('bound_sweat_purge_review')
   if not g or g['state']!=st:return None
   refs={r for pol in ('Y','N') for group in g['evidence'][pol] for r in group}
   if not refs<=basis.keys():return None
   why='所选两次事件的顺序证据相互冲突，先澄清再继续；不是路径关闭。' if st=='C' else '尚无能绑定所选两次实际事件的顺序证据；不是明确反向。'
   return out('order_conflict' if st=='C' else 'order_unbound',147,why,refs)
 if rt=='302' and st=='N' and row.get('next') is None and row.get('candidate') is None and isinstance(t,list):
  groups=[]
  for b in t:
   [g]=[g for g in b['slots'] if g['key']=='current_course_phase']
   if g['state']!='N' or not g['negativeIds']:return None
   for i in g['negativeIds']:
    r=basis.get(i)
    if not r or (r['key'],r['state'],r['value'],r['assessment'],r['ref'])!=('current_course_phase','Y','late',b['bindings']['assessment'],b['bindings']['onset_anchor_id']):return None
    groups.append(i)
  if groups:return out('relative_stage_late',302,'所选同程复评明确为较晚阶段，不满足相对早期门；未使用硬性日数或小时阈值。',groups)
 return None

