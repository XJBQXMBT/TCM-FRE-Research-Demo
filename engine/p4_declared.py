"""Independent evaluation of the frozen declarative grammar, synthetic only."""
from collections import Counter
from v1_cohort import INDICES,sessions
from v1_receipt import e,rules,issue

def truth(expr,values):
    stack=[]
    for op in expr:
        if op.startswith("atom:"):stack.append(values[op[5:]])
        elif op=="not":stack.append(2-stack.pop())
        elif op in ("and","or"):
            a,b=stack.pop(),stack.pop()
            stack.append((min if op=="and" else max)(a,b))
        else:raise ValueError(op)
    result,=stack
    return result

def audit(p,cert):
    scope=p["scope"]
    rule,=p["rules"]
    row,=cert["reply"]["rows"]
    assert cert["cutoff"]==scope["cutoff"] and rule["scopeExpr"]==["top"]
    assert rule["id"]==cert["rule"]==row["id"] and row["source"]==rule["source"]
    assert rule["clause"]==cert["clause"]==row["clause"]
    values={}
    used=[]
    for spec,slot in zip(rule["slots"],row["slots"],strict=True):
        key=spec["id"]
        accepted={"Y":[],"N":[]}
        for x in p["evidence"]:
            if any(x[k]!=scope[k] for k in ("patient","registry","episode","assessment")):continue
            if x["visible"]>scope["cutoff"] or x["at"]>scope["at"]:continue
            if (x["rule"],x["slot"],x["role"],x["time"])!=(rule["id"],key,spec["role"],spec["time"]):continue
            accepted[x["state"]].append(x["id"])
        y,n=accepted["Y"],accepted["N"]
        used.extend(y+n)
        state="C" if y and n else "Y" if y else "N" if n else "U"
        assert slot==dict(key=key,state=state,positiveIds=y,negativeIds=n+[]),key
        assert key not in values
        values[key]="NUYC".index(state)
    expr=rule["guardExpr"]
    expected="C" if 3 in values.values() else "NUY"[truth(expr,values)]
    next_key=None
    if expected=="C":next_key=next(k for k,v in values.items() if v==3)
    if expected=="U":
        next_key=next((k for k,v in values.items() if v==1 and
                       any(truth(expr,dict(values,**{k:z}))!=1 for z in [0,2])),None)
    assert (row["result"],row["next"])==(expected,next_key),(rule["id"],expected,next_key,row["next"])
    assert row["status"]==dict(Y="matched",N="closed",U="ask",C="conflict")[expected]
    assert bool(row["candidate"])==(expected=="Y")
    return expected,used,next_key

tasks=[]
for index in INDICES:
    sid,s=sessions[index]
    card=dict(s["initial"],records=[a for a in s["answers"] if a])
    for rule in rules.values():
        if set(rule["cues"]).intersection(card["seed"]):
            packet,_=e.declared(rule,card)
            tasks.append((sid,rule,packet))
stats=Counter()
seen=set()
for (sid,rule,p),cert in zip(tasks,issue([p for _,_,p in tasks]),strict=True):
    state,used,key=audit(p,cert)
    if state=="Y":assert cert["reply"]["rows"][0]["candidate"]==rule["target"]["name"]
    seen.add(rule["id"])
    stats[state]+=1
    stats["links"]+=len(used)
    stats["pending_without_single_change"]+=state=="U" and key is None
    print("consumption",sid,rule["id"],state,key,used)
print("declared end frames",len(tasks),len(seen),stats)
