"""User-specified hypothetical records, never added to the live case."""
from v1_live import structured,admit_step,e,rs,cat,shutil,json

def trial(card,frame,records,prior,temporal):
    if not isinstance(records,list) or not records or len(records)+len(card["records"])>120:
        raise ValueError("需非空合成记录数组且总记录不超过120")
    def run(cards):
        return e.batch(cards,rs,cat,shutil.which("lean"),True,True,prior,temporal)
    full=card
    step=frame
    for i,record in enumerate(records):
        if i:step,=run([full])
        full=admit_step(full,step,json.dumps(record))
    variants=[full]+[dict(card,records=card["records"]+records[:i]+records[i+1:]) for i in range(len(records))]
    return compare(frame,records,run(variants))

def compare(frame,records,runs):
    from v1_live import grouped_states
    def keyed(f):
        groups=grouped_states(f)
        return {r["route"]:(dict(state=groups[r["route"]],candidate=None)
                if groups[r["route"]][0]=="external" else r) for r in f["results"]}
    if len(runs)!=len(records)+1:raise ValueError("重放数量不符")
    before=keyed(frame)
    after,*omit=map(keyed,runs)
    if any(rows.keys()!=before.keys() for rows in [after,*omit]):raise ValueError("重放范围变化")
    if any(r["state"] in ("C","X") for r in runs[0]["results"]):
        raise ValueError("假设产生冲突或读法分歧，暂停")
    result=dict(保持=[],变化={},适配器补证=[])
    for route,old in before.items():
        new=after[route]
        if old["state"]==new["state"]:result["保持"].append(route)
        else:result["变化"][route]=[old["state"],new["state"]]
        if route.startswith("bulk-") or old["state"]!="U" or new["state"]!="Y" or not new.get("candidate"):continue
        deleted=[rows[route]["state"] for rows in omit]
        if not all(state=="U" for state in deleted):
            if "X" in deleted and set(deleted)<={"U","X"}:
                result.setdefault("单删出现分歧，未计严格补证",[]).append(dict(
                    route=route,source=e.source_locator(new["source"]),
                    without={r["id"]:state for r,state in zip(records,deleted,strict=True)}))
            continue
        result["适配器补证"].append(dict(route=route,candidate=new["candidate"],source=e.source_locator(new["source"]),
            without={r["id"]:state for r,state in zip(records,deleted,strict=True)}))
    return result
