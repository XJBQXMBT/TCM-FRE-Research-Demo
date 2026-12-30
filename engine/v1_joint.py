"""Generate hypotheses only. The frozen engine checks every displayed bundle."""
from itertools import product
from agenda import e,rs,cat
import shutil

def bundles(rule,row):
    slots={s["key"]:s for s in rule["slots"]}
    states={s["key"]:s["state"] for s in row["slots"]}
    if states.keys()!=slots.keys() or any(s["phase"]!="CURRENT" or s.get("binding") for s in slots.values()):
        return
    if "C" in states.values():return
    guard=rule["guard"]
    signs={key:set() for key in slots}
    for i,t in enumerate(guard):
        if t.startswith("atom:"):
            signs[t[5:]].add("N" if guard[i+1:i+2]==["not"] else "Y")
        elif t=="not" and (not i or not guard[i-1].startswith("atom:")):return
        elif t not in ("and","or","not"):return
    missing=[k for k in slots if states[k]=="U"]
    if missing:
        for values in product(*(sorted(signs[k]) for k in missing)):
            yield [(slots[k],v) for k,v in zip(missing,values)]

def prepare(card,frame):
    from v1_live import reply
    by_id={"bulk-"+x["id"]:x for x in rs}
    jobs=[]
    cases=[]
    for row in frame["results"]:
        route=row["route"]
        if route not in by_id or row["state"]!="U":continue
        for bundle in bundles(by_id[route],row):
            if len(card["records"])+len(bundle)>120:continue
            trial=card
            for slot,sign in bundle:
                q=dict(slot,assessment=card["frame"]["assessment"])
                trial=reply(trial,dict(row,next=q),sign)
            base=len(card["records"])
            jobs.append((row,bundle,len(cases)))
            cases.append(trial)
            rec=trial["records"]
            for i in range(base,len(rec)):
                cases.append(dict(trial,records=rec[:i]+rec[i+1:]))
    return jobs,cases

def joint(card,frame,prior,temporal):
    jobs,cases=prepare(card,frame)
    if not jobs:return []
    runs=e.batch(cases,rs,cat,shutil.which("lean"),True,True,prior,temporal)
    if len(runs)!=len(cases):raise ValueError("重放数量不符")
    return verify(jobs,runs,cases)

def verify(jobs,runs,cases):
    from v1_receipt import rules,issue,verify as check
    results=[]
    requests=[]
    for row,bundle,start in jobs:
        route=row["route"]
        def select(run):
            r,=[x for x in run["results"] if x["route"]==route]
            if r["rule_sha256"]!=row["rule_sha256"]:raise ValueError("版本变化")
            return r
        full=select(runs[start])
        if full["state"]!="Y" or not full["candidate"]:continue
        removals=[select(runs[start+i+1]) for i in range(len(bundle))]
        retained=[s for s in row["slots"] if s["state"]!="U"]
        for replay in [full,*removals]:
            if not all(s in replay["slots"] for s in retained):
                raise ValueError("既有证据的状态或引用变化")
        deleted=[r["state"] for r in removals]
        if not all(s=="U" for s in deleted):continue
        trial=cases[start]
        rule=rules[row["catalogue"]]
        packet,trace=e.declared(rule,trial)
        requests.append((rule,packet,trace,full))
        additions=trial["records"][-len(bundle):]
        changes=[]
        for (s,v),d,rec in zip(bundle,deleted,additions,strict=True):
            slot,=[x for x in full["slots"] if x["key"]==s["key"]]
            ids=slot["positiveIds" if v=="Y" else "negativeIds"]
            if rec["id"] not in ids or slot["state"]!=v:
                raise ValueError("假设记录与实际证据不一致")
            changes.append(dict(key=s["key"],question=s["ask"],value=s["value"],
                                answer=v,without=d,record=rec["id"]))
        results.append(dict(route=route,source=e.source_locator(full["source"]),candidate=full["candidate"],role=full["role"],
                            retained=retained,changes=changes))
    if requests:
        certs=issue([job[1] for job in requests])
        for result,job,cert in zip(results,requests,certs,strict=True):
            check(*job,cert)
            result["hypothetical_receipt"]=cert
    return results
