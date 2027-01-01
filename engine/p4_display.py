"""Bind each declared display to actual guided answers, without changing the interface."""
from collections import Counter
from v1_live import declared_positives,e
from v1_receipt import rules,verify
from copy import deepcopy

def check_separation(out):
    pending={o["route"] for q in out.get("pending",[]) for o in q["owners"]}
    if bool(pending)!=(out["stop"]=="unrecorded"):
        raise ValueError("stop disagrees with outstanding questions")
    for receipt in out["receipts"]:
        route=receipt["route"]
        if route in pending:raise ValueError("pending route issued")
        views=[x for x in out["literature"] if x["route"]==route]
        if len(views)!=1 or views[0]["source"]!=receipt["source"] or views[0]["name"]!=receipt["candidate"]:
            raise ValueError("display lost its anchor")
    return pending

def anchored(out,frame):
    expected=declared_positives(frame)
    if Counter(x["route"] for x in expected)!=Counter(x["route"] for x in out["receipts"]):
        raise ValueError("receipt inventory")
    for row in expected:
        route=row["route"]
        view,=[x for x in out["literature"] if x["route"]==route]
        receipt,=[x for x in out["receipts"] if x["route"]==route]
        if (view["source"]!=e.source_locator(row["source"]) or view["name"]!=row["candidate"]
            or view["item"]!=row["catalogue"] or view["role"]!="named" or view["formal"] is not False
            or receipt["rule_sha256"]!=row["rule_sha256"]):
            raise ValueError("changed documentary identity")

def inspect_display(sid,out,card,frame):
    pending=check_separation(out)
    anchored(out,frame)
    observations=[r for turn in out["audit"] for r in turn["records"]]
    assert observations==card["records"],sid
    by_id={r["id"]:r for r in observations}
    assert len(by_id)==len(observations)
    declared=declared_positives(frame)
    assert Counter(x["route"] for x in out["receipts"])==Counter(x["route"] for x in declared)
    counts=Counter()
    if declared and pending:
        counts["mixed_sessions"]+=1
        counts["pending_routes_in_mixed"]+=len(pending)
        for fault in ("false_complete","borrow","wrong_source","duplicate"):
            bad=deepcopy(out)
            receipt=bad["receipts"][0]
            view,=[v for v in bad["literature"] if v["route"]==receipt["route"]]
            if fault=="false_complete":bad["stop"]="complete"
            if fault=="borrow":receipt["route"]=view["route"]=sorted(pending)[0]
            if fault=="wrong_source":view["source"]=None
            if fault=="duplicate":bad["literature"].append(view)
            try:check_separation(bad)
            except ValueError:counts["denied"]+=1
            else:raise AssertionError((sid,fault))
    for row in declared:
        route=row["route"]
        for fault in ("omit","paired_source","paired_name","false_approval","role","version"):
            bad=deepcopy(out)
            v,=[x for x in bad["literature"] if x["route"]==route]
            r,=[x for x in bad["receipts"] if x["route"]==route]
            if fault=="omit":
                bad["literature"].remove(v)
                bad["receipts"].remove(r)
            if fault=="paired_source":v["source"]=r["source"]=dict(v["source"],start=v["source"]["start"]+1)
            if fault=="paired_name":v["name"]=r["candidate"]="synthetic-substitution"
            if fault=="false_approval":v["formal"]=True
            if fault=="role":v["role"]="external"
            if fault=="version":r["rule_sha256"]="0"*64
            check_separation(bad)
            try:anchored(bad,frame)
            except ValueError:counts["anchor_denied"]+=1
            else:raise AssertionError((sid,route,fault))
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
