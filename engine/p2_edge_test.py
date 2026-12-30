"""Probe the distinction between a witnessed event and a before edge."""
from v1_cohort import sessions
from v1_live import e,rs,cat,shutil
cases=[]
meta=[]
for idx in [194,268,376,434]:
    base=sessions[idx][1]
    answers=[r for r in base["answers"] if r]
    def append(name,records):
        cases.append(dict(base["initial"],records=records))
        meta.append((idx,name))
    append("base",answers)
    for i,a in enumerate(answers):
        key=a["key"]
        if "precedes" in key or "before" in key or key=="onset_of_same_literary_course":
            append(key+" omit",answers[:i]+answers[i+1:])
            if a["ref"]:
                append(key+" swap",answers[:i]+[dict(a,ref="foreign")]+answers[i+1:])
frames=e.batch(cases,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
targets={194:"r76_5",268:"r165_1-bound-study",376:"r147_2-actual-distinct-chain-relative-v1",434:"104"}
assert len(frames)==21
for (idx,name),frame in zip(meta,frames,strict=True):
    r,=[r for r in frame["results"] if r["route"]==targets[idx]]
    ok=name=="base"
    assert r["state"]==("Y" if ok else "U") and bool(r.get("candidate"))==ok,(name,r["state"])
print("4 complete, 9 omissions and 8 swapped references withheld")
