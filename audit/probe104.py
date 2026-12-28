"""A/B/C public probe: one native question at a controlled prefix, no private fixtures."""
import argparse,json,sys,tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'interactive'))
import scoped_walk as w
from share104 import KEY, R104, R379
from hashlib import sha256
import zipfile

PIN='3b4c850caee812ea99e91e48bc47801f48e41e080f932e85b1f5e8f6dc15953f'
def main():
 p=argparse.ArgumentParser()
 p.add_argument('frozen',type=Path);p.add_argument('--lean',required=True)
 a=p.parse_args()
 assert sha256(a.frozen.read_bytes()).hexdigest()==PIN
 frame=dict(case='review-person',course='review-course',assessment='review-selected',at=60,cutoff=90)
 def rec(i,key,value):
  return dict(id=f'review-record-{i}',case=frame['case'],course=frame['course'],assessment=frame['assessment'],
              state='Y',at=60,visible=62,key=key,ref=None,value=value)
 prefix=[rec(i,k,v) for i,(k,v) in enumerate((
  ('shanghan_context','independent_literary_context'),('course_continued_phase','continued'),
  ('unresolved','documented_unresolved'),('chest_flank_fullness','direct_observation')),1)]
 card=dict(mode='synthetic-only',seed=['胸胁满','呕吐','下利'],frame=frame,records=prefix)
 with tempfile.TemporaryDirectory(prefix='tcm-audit104-') as tmp:
  g=Path(tmp)
  # Fixed pinned archive; never use a caller-supplied unpinned archive.
  with zipfile.ZipFile(a.frozen) as z:z.extractall(g)
  version=__import__('subprocess').check_output([a.lean,'--version'],encoding='utf8')
  assert 'version 4.24.0,' in version
  m=w.load(g);c=m.catalogue();rules=m.ruleset([g/'rules'],c);old=m.old15();t=m.temporal_registrations()
  out=w.evaluate(m,g,card,a.lean,(c,rules,old,t))
  ops=w.issue(card,out,'audit-probe')
  [h]=[k for k,v in ops.items() if v['question'].get('shared_gate',{}).get('adapter')=='Song104-379-exact-current']
  assert not ops[h]['ambiguous']
  assert {x['route'] for x in ops[h]['question']['affects_routes']}=={R104,R379}
  evidence=rec(5,KEY,'direct_observation')
  verdict={}
  for lab,x in [('A_ref',dict(evidence,ref='wrong-event')),
                ('A_value',dict(evidence,value='wants-to-vomit')),
                ('B_cutoff',dict(evidence,visible=91))]:
   try:w.admit(m,card,ops,h+' '+json.dumps(x))
   except ValueError as e:verdict[lab]=dict(rejected=True,reason=str(e))
   else:raise AssertionError(lab)
   assert card['records']==prefix and len(prefix)==4
  states={r['route']:r['state'] for r in out['results'] if r['route'] in (R104,R379)}
  assert states=={R104:'U',R379:'U'},states
  verdict['C_no_submission']=states
  ok=w.admit(m,card,ops,h+' '+json.dumps(evidence))
  assert len(ok['records'])==5 and ok['records'][-1]==evidence and len(card['records'])==4
  verdict['positive_admission']=True
  print(json.dumps(dict(frozen_zip_sha256=PIN,lean='4.24.0',replay='one live native frame at synthetic prefix; same production admit function; no CLI exit-code assertion',checks=verdict),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
