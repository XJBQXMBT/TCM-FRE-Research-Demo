"""Replay only the preselected positive cohort. No private traces or target in solver inputs."""
from v1_live import e,rs,cat,shutil,json,admit_step,start
from plan_data import D
from v1_anchor import inspect
from v1_form_test import replay
import hashlib
from v1_cohort import INDICES, DIGEST, items, sessions
cards=[]
jobs=[]
for idx in INDICES:
    sid,case=sessions[idx]
    card=case["initial"]
    start(card["seed"])
    assert not card["records"]
    pos=len(cards)
    cards.append(card)
    answers=[a for a in case["answers"] if a is not None]
    for a in answers:
        card=dict(card,records=card["records"]+[a])
        cards.append(card)
    jobs.append((sid,pos,answers))
print("recomputing",len(cards),"frames",flush=True)
from p2_snapshot import audit,trace_audit,owners_audit,other_audit
snapshots=json.loads(json.dumps(cards))
runs=e.batch(cards,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
assert len(runs)==len(cards)
audit(snapshots,runs,rs)
trace_audit(snapshots,runs)
owners_audit(snapshots,runs)
other_audit(snapshots,runs)
from p2_scoped_refs import scope_audit,role_audit,compare_frame_roles
scope_audit(snapshots,runs)
role_audit(jobs,runs)
compare_frame_roles(jobs,runs)
rows=[]
locations=[]
from p2_snapshot import level,render_levels
entries=[]
for sid,pos,answers in jobs:
    for i,a in enumerate(answers):
        assert admit_step(cards[pos+i],runs[pos+i],json.dumps(a))==cards[pos+i+1],(sid,i)
        assert replay(cards[pos+i],runs[pos+i],a)==cards[pos+i+1]
    end=runs[pos+len(answers)]
    session=dict(initial=cards[pos],frames=[dict(answer=a) for a in answers]+[end])
    for r in end["results"]:
        name=r.get("candidate") or r.get("documentary_outlet")
        if not name:continue
        key=items[name]["id"]
        src=r["source"]
        loc=src if isinstance(src,str) else str(src.get("clause") or src.get("location"))
        role=inspect({key:items[name]},key,session,str(r["route"]),loc)
        assert role in ("named","external"),(sid,role)
        entries.append((key,sid,str(r["route"]),role,level(r)))
        locations.append([key,sid,str(r["route"]),loc])
        rows.append([key,sid,str(r["route"]),role])
assert hashlib.sha256(json.dumps(sorted(locations)).encode()).hexdigest()=="e959994396c5cfe5ef57bc2ac20563a7082371b782e63dfe459391350b2638f1"
assert hashlib.sha256(json.dumps(sorted(rows)).encode()).hexdigest()==DIGEST
for role,total in [("named",111),("external",2)]:
    keys={k for k,_,_,v in rows if v==role}
    assert len(keys)==total
    print(role,len(keys))
assert len(rows)==134 and len({s for _,s,_,_ in rows})==128
print("128 admitted sessions, 134 verified outlets",DIGEST)
from pathlib import Path
assert len(set((k,r,t,tag) for k,_,r,t,tag in entries))==113
assert Path(__file__).with_name("P2_LEVELS.md").read_text(encoding="utf8")==render_levels(entries)
from p2_frame_pin import check as check_frame_history
check_frame_history(jobs,runs)

from p2_guided import literature
shown=[]
for sid,pos,answers in jobs:
    for entry in literature(snapshots[pos+len(answers)],runs[pos+len(answers)]):
        assert entry["formal"] is False and entry["source"]
        shown.append([entry["item"],sid,str(entry["route"]),entry["role"]])
assert sorted(shown)==sorted(rows)
print("guided display matches all",len(shown),"literary exits")
from p2_step_diff import alignment
alignment(jobs,snapshots,runs)
