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
                if route=="149":
                    item=result["单删出现分歧，未计严格补证"][-1]
                    def describe(row):
                        trace=row.get("source_trace",[])
                        if len(trace)!=1 or e.source_locator(row["source"])!=item["source"]:
                            return None
                        a=trace[0]
                        raw=a["original"]
                        return dict(绑定=a["binding"],状态=row["state"],读法=raw["readings"],
                                    追问=(row.get("next") or {}).get("key"))
                    parts=[describe(r) for r in [old,new,*[o[route] for o in omit]]]
                    if all(parts) and all(x["绑定"]==parts[0]["绑定"] for x in parts):
                        item["原状态"],item["补齐"]=parts[:2]
                        item["逐项删除"]=[dict(删除=r["key"],记录=r["id"],**detail)
                                          for r,detail in zip(records,parts[2:],strict=True)]
                        item["说明"]="逐项删除均失去肯定。X 代表读法分歧，仍可补问。严格全 U 未通过。"
            continue
        result["适配器补证"].append(dict(route=route,candidate=new["candidate"],source=e.source_locator(new["source"]),
            without={r["id"]:state for r,state in zip(records,deleted,strict=True)}))
    return result
