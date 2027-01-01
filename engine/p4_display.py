"""Bind each declared display to actual guided answers, without changing the interface."""
from collections import Counter
from v1_live import declared_positives,e
from v1_receipt import rules,verify

def inspect_display(sid,out,card,frame):
    observations=[r for turn in out["audit"] for r in turn["records"]]
    assert observations==card["records"],sid
    by_id={r["id"]:r for r in observations}
    assert len(by_id)==len(observations)
    declared=declared_positives(frame)
    assert Counter(x["route"] for x in out["receipts"])==Counter(x["route"] for x in declared)
    counts=Counter()
    for row in declared:
        route=row["route"]
        view,=[x for x in out["literature"] if x["route"]==route]
        receipt,=[x for x in out["receipts"] if x["route"]==route]
        rule=rules[row["catalogue"]]
        packet,trace=e.declared(rule,card)
        fresh=verify(rule,packet,trace,row,receipt["certificate"])
        assert view["name"]==receipt["candidate"]==fresh["candidate"]
        assert view["item"]==row["catalogue"] and not view["formal"]
        assert view["source"]==receipt["source"]==e.source_locator(fresh["source"])
        assert receipt["rule_sha256"]==fresh["rule_sha256"] and receipt["role"]==fresh["role"]
        ids=[]
        for slot in fresh["slots"]:
            for field,sign in (("positiveIds","Y"),("negativeIds","N")):
                for rid in slot[field]:
                    actual=by_id[rid]
                    assert actual["state"]==sign and actual["key"]==slot["key"]
                    ids.append(rid)
        assert ids and Counter(ids)==Counter(r["id"] for r in fresh["source_trace"])
        assert all(by_id[r["id"]]==r for r in fresh["source_trace"])
        print("display receipt",sid,route,out["stop"],ids)
        counts[out["stop"]]+=1
        counts["links"]+=len(ids)
    return counts
