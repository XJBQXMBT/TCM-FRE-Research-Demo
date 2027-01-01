"""Frozen synthetic §13. A scope probe, not a formula selection benchmark."""
from v1_cohort import sessions
from v1_receipt import issue,rules,e,verify
from copy import deepcopy

sid,session=sessions[0]
assert sid=="wave1.1"
card=dict(session["initial"],records=[x for x in session["answers"] if x])
rule=rules["XU113-001"]
base,trace=e.declared(rule,card)
r,=base["rules"]
assert r["clause"]==13 and r["scopeExpr"]==["top"]
keys=[s["id"] for s in r["slots"]]
assert r["guardExpr"]==["atom:"+keys[0]]+[v for k in keys[1:] for v in ("atom:"+k,"and")]
q=base["scope"]
cases={"full":(base,"Y")}
for i,ev in enumerate(base["evidence"]):
    for field,val in [("remove",None),("state","N"),("conflict",None),("visible",q["cutoff"]),
                      ("visible",q["cutoff"]+1),("at",q["at"]+1),
                      *((k,"other") for k in ("registry","patient","episode","assessment","rule","slot","role","time"))]:
        p=deepcopy(base)
        if field=="remove":p["evidence"].pop(i)
        elif field=="conflict":p["evidence"].append(dict(ev,id="contra",state="N"))
        else:p["evidence"][i][field]=val
        want="N" if field=="state" else "C" if field=="conflict" else "Y" if field=="visible" and val==q["cutoff"] else "U"
        cases[i,field,val]=(p,want)
certs=issue([p for p,want in cases.values()])
from collections import Counter
counts=Counter()
for (label,(p,want)),cert in zip(cases.items(),certs,strict=True):
    row,=cert["reply"]["rows"]
    assert cert["rule"]==row["id"]==r["id"] and cert["cutoff"]==q["cutoff"]
    assert row["clause"]==13 and row["source"]==r["source"],row["source"].keys()
    states=[]
    for spec,actual in zip(r["slots"],row["slots"],strict=True):
        identity={k:q[k] for k in ("patient","episode","assessment","registry")}
        identity.update(slot=spec["id"],rule=r["id"],role=spec["role"],time=spec["time"])
        ids={s:[x["id"] for x in p["evidence"] if x["state"]==s and identity.items()<=x.items()
                and x["visible"]<=q["cutoff"] and x["at"]<=q["at"]] for s in "YN"}
        state="C" if ids["Y"] and ids["N"] else "Y" if ids["Y"] else "N" if ids["N"] else "U"
        assert actual==dict(key=spec["id"],positiveIds=ids["Y"],negativeIds=ids["N"],state=state),label
        states.append(state)
    expected=next((s for s in "CNU" if s in states),"Y")
    assert expected==row["result"]==want,label
    assert row["status"]==dict(Y="matched",N="closed",U="ask",C="conflict")[want]
    assert row["candidate"]==(rule["target"]["name"] if want=="Y" else None)
    assert (row["target"] is not None)==(want=="Y")
    if want in ("C","U"):assert row["next"]==keys[states.index(want)]
    counts[want]+=1
assert counts=={"Y":6,"N":5,"C":5,"U":55}
print(sid,r["id"],[x["id"] for x in base["evidence"]],counts)

original=certs[0]
archive=e.evaluate_reply(rule,base,trace,original["reply"],True)
assert verify(rule,base,trace,archive,original)==archive
for field in ("source","wrong_existing_id","missing_id","extra_id","trace","cutoff"):
    bad=deepcopy(original)
    result,=bad["reply"]["rows"]
    ids=result["slots"][0]["positiveIds"]
    supplied=deepcopy(archive)
    if field=="source":result["source"]["start"]+=1
    if field=="wrong_existing_id":ids[0]=result["slots"][1]["positiveIds"][0]
    if field=="missing_id":ids.clear()
    if field=="extra_id":ids.append("foreign")
    if field=="trace":supplied["source_trace"][0]["assessment"]="foreign"
    if field=="cutoff":bad["cutoff"]+=1
    try:verify(rule,base,trace,supplied,bad)
    except ValueError:continue
    raise AssertionError(("substitution accepted",field))
print("six substitutions rejected with unchanged candidate")
