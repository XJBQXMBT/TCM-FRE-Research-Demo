"""Offline synthetic form transfer. Never feed a formula or a target route to the solver."""
from collections import Counter
from v1_live import start_args,e,rs,cat,shutil
from v1_cohort import INDICES,sessions
from p2_cues import vocabulary,inspect_cue
from p2_guided import literature
from v1_form_test import replay
from p2_space import prompt,NeedsStructure
from v1_form import options

import copy

book=vocabulary()
cards=[]
jobs=[]
counts=Counter()
for i in INDICES:
    sid,s=sessions[i]
    orig=s["initial"]
    f=orig["frame"]
    assert not orig["records"]
    cues=[inspect_cue(w,book) for w in orig["seed"]]
    assert all(x["exact"] for x in cues)
    card=start_args(["--frame",str(f["at"]),str(f["cutoff"]),*[x["lookup"] for x in cues]])
    pos=len(cards)
    cards.append(card)
    for old in s["answers"]:
        if old is None:continue
        assert old["case"]==f["case"] and old["course"]==f["course"]
        a=dict(old,case="synthetic-live",course="course-one")
        if a["assessment"]==f["assessment"]:a["assessment"]="now"
        elif a["assessment"]=="now":raise ValueError("assessment collision")
        card=dict(card,records=card["records"]+[a])
        cards.append(card)
    jobs.append((sid,pos,len(cards)-1))
print("hypothetical prefix frames",len(cards),flush=True)
runs=e.batch(copy.deepcopy(cards),rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
assert len(runs)==len(cards)
from v1_cohort import DIGEST
import hashlib,json
original=[dict(sessions[i][1]["initial"],records=[a for a in sessions[i][1]["answers"] if a is not None]) for i in INDICES]
ends=e.batch(copy.deepcopy(original),rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
def exits(items,sid):
    return sorted((x["item"],sid,str(x["route"]),x["role"]) for x in items)
reference={sid:literature(c,f) for (sid,_,_),c,f in zip(jobs,original,ends,strict=True)}
expected=sorted(row for sid,items in reference.items() for row in exits(items,sid))
assert hashlib.sha256(json.dumps(expected).encode()).hexdigest()==DIGEST
rows=[]
pending=[]
blocked=[]
for sid,pos,end in jobs:
    card=cards[pos]
    for j in range(pos,end+1):
        frame=runs[j]
        if any(r["state"] in ("C","X") for r in frame["results"]):
            counts["clarify"]+=1
            blocked.append((sid,j-pos))
            break
        if j==end:
            shown=literature(card,frame)
            assert sorted(shown,key=str)==sorted(reference[sid],key=str)
            if any(r.get("next") for r in frame["results"]):
                assert options(frame)
                pending.extend(exits(shown,sid))
                counts["still open"]+=1
                continue
            assert shown
            rows.extend((x["item"],sid,x["route"],x["role"]) for x in shown)
            counts["complete"]+=1
            continue
        a=cards[j+1]["records"][-1]
        try:t,_=prompt(card,frame,set())
        except NeedsStructure:channel="form"
        else:channel="manual"
        assert a["key"] in options(frame)
        card=replay(card,frame,a)
        assert card==cards[j+1]
        counts[channel]+=1
print("replayed prefix",counts,"outputs",len(rows),"items",len({x[0] for x in rows}))

assert blocked==[("prior15.14",4)]
assert counts==dict(form=503,manual=304,complete=73,**{"still open":54,"clarify":1})
assert sorted(rows+pending+exits(reference[blocked[0][0]],blocked[0][0]))==expected
print("pending literary rows (not terminal)",len(pending),"blocked",blocked,"terminal roles",Counter(x[3] for x in rows))
from p2_operator_replay import verify
verify(jobs,cards,runs,reference)
