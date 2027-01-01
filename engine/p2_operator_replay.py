"""Replay real guided I/O with a strict cache of freshly computed Lean frames."""
from collections import Counter
from unittest.mock import patch
from p2_guided import guided
from v1_live import e
from v1_form import options
from p2_space import digest

def verify(jobs,cards,runs,reference):
    from p4_display import inspect_display
    display=Counter()
    from v1_live import declared_positives
    import v1_receipt
    import json
    def key(p):
        return json.dumps(p,sort_keys=True,allow_nan=False)
    packets={}
    for sid,pos,end in jobs:
        if any(r["state"] in ("C","X") for f in runs[end:end+1] for r in f["results"]):
            continue
        for row in declared_positives(runs[end]):
            packet,_=e.declared(v1_receipt.rules[row["catalogue"]],cards[end])
            packets[key(packet)]=packet
    issued=dict(zip(packets,v1_receipt.issue(list(packets.values())),strict=True))
    used=set()
    def lookup(request):
        keys=[key(p) for p in request]
        used.update(keys)
        return [issued[k] for k in keys]
    from p2_residual import review,check
    collisions=Counter()
    from p2_index import catalogue,gaps
    index=catalogue(gaps())
    labels=Counter()
    pending=Counter()
    stops=Counter()
    unknown=Counter()
    from p2_offer import compare
    audited=Counter()
    linkage=Counter()
    refs233=Counter()
    local76=Counter()
    unresolved_scope=Counter()
    gaps_seen=Counter()
    count=0
    for sid,pos,end in jobs:
        first=cards[pos]
        f=first["frame"]
        history=[]
        queue=[]
        def batch(batch,*args,**kwargs):
            card,=batch
            j=pos+len(card["records"])
            assert j<=end and card==cards[j],(sid,j)
            history.append(j)
            if len(history)>end-pos+200:raise AssertionError("loop")
            return [runs[j]]
        variant="normal"
        def read(label):
            if queue:return queue.pop(0)
            j=history[-1]
            if label.startswith("有 /"):
                if j<end:return "/form"
                unknown["simple"]+=1
                return "U"
            assert label.startswith("选问题"),label
            if j==end:
                unknown["form"]+=1
                queue.append("U")
                return "1"
            a=cards[j+1]["records"][-1]
            v=a["value"]
            if j==pos+4 and sid=="prior15.14":
                if variant=="unknown":
                    queue.append("U")
                    return "1"
                if variant=="foreign":a=dict(a,ref="foreign")
                if variant=="review":a=dict(a,assessment="foreign")
            queue.extend([a["state"],a["id"],a["assessment"],str(a["at"]),str(a["visible"]),
                          a["ref"] or "","#"+str(v) if type(v)==int else v or "","OK"])
            return str(options(runs[j]).index(a["key"])+1)
        with patch.object(e,"batch",batch),patch.object(v1_receipt,"issue",lookup):
            if sid=="prior15.14":
                for variant in ("unknown","foreign","review"):
                    denied=guided(first["seed"],read,lambda *_:None,clock=(f["at"],f["cutoff"]))
                    assert denied["stop"]=="clarify" and not denied["receipts"] and not denied.get("literature")
                    assert len(denied["audit"])==4 and not queue
                    history.clear()
                variant="normal"
            out=guided(first["seed"],read,lambda *_:None,clock=(f["at"],f["cutoff"]))
        assert not queue
        stops[out["stop"]]+=1
        written=[r for step in out["audit"] for r in step["records"]]
        assert written==cards[history[-1]]["records"]
        j=pos
        for step in out["audit"]:
            if not step["records"]:continue
            record,=step["records"]
            actual=step["offered"]
            assert record==cards[j+1]["records"][-1]
            compare(cards[j],runs[j],record,actual)
            expected=Counter((r["route"],digest(e.source_locator(r["source"])))
                for r in runs[j]["results"] if (r.get("next") or {}).get("key")==record["key"])
            assert expected==Counter((x["route"],digest(x["source"])) for x in actual["questions"])
            follow=step["following"]
            assert len(follow)==sum(expected.values())
            for ref,item in zip(actual["questions"],follow,strict=True):
                assert item["scope"]==ref["scope"] and item["route"]==ref["route"]
                matches=[r for r in runs[j+1]["results"] if r["route"]==item["route"]
                         and e.source_locator(r["source"])==ref["source"]]
                assert len(matches)==item["match_count"]
                if len(matches)==1:assert matches[0]["state"]==item["state"]
                linkage[item["trace"]]+=1
                if item["trace"]=="unresolved":
                    gaps_seen[item["gap"]]+=1
                    if item["gap"]=="no_verified_reference":
                        # Same clock is not same assessment. A ref may name an event, not an input ID.
                        f0=cards[j+1]["frame"]
                        assert item["state"]=="U" and record["visible"]<=f0["cutoff"]
                        scope=(record["assessment"]==f0["assessment"],record["at"]==f0["at"],
                               bool(record["ref"]))
                        unresolved_scope[scope]+=1
                        if item["route"]=="r29_4":
                            if record["key"]=="gancao_ginger_actually_administered":
                                assert record["value"]=="OnlyOrdered"
                            else:
                                assert record["key"]=="same_dose_full_limb_cold_resolved"
                                doses=[a["assessment"] for a in cards[j]["records"]
                                       if a["key"]=="gancao_ginger_actually_administered"]
                                assert doses and record["ref"] not in doses
                    if item["gap"]=="ambiguous_row":
                        from p2_offer import documentary_links
                        from copy import deepcopy
                        assert item["documentary_refs"]==documentary_links(matches[::-1],record,cards[j+1])
                        refs233[len(item["documentary_refs"])]+=1
                        wrong=deepcopy(matches)
                        wrong[0]["source_trace"]["outlets"][0]["endpoint_id"]="foreign"
                        try:documentary_links(wrong,record,cards[j+1])
                        except ValueError:pass
                        else:raise AssertionError("foreign endpoint")
                        assert len(matches)>1 and "state" not in item and "next_key" not in item
                    if item["gap"]=="state_only":
                        assert item["route"]=="233" and item["reconstructed_state"] in ("Y","N","U","C")
                    if item["gap"]=="not_in_derived_receipts":
                        trace=matches[0]["source_trace"]
                        evidence=item["local_condition"]
                        if evidence is None:
                            local_key={"observed_short_qi":"short_qi","actual_vomiting":"vomiting"}[record["key"]]
                            condition=trace["conditions"][local_key]
                            f76=cards[j+1]["frame"]
                            assert record["assessment"]!=f76["assessment"] and record["at"]==f76["at"]
                            assert condition["state"]=="U" and condition["refIds"]=={"Y":[],"N":[]}
                            local76[local_key]+=1
                        else:
                            condition=trace["conditions"][evidence["condition"]]
                            local76[evidence["kind"]]+=1
                            assert evidence["kind"]=="event_without_relation"
                            assert evidence["state"]==condition["state"]=="U"
                            assert condition["events"][record["id"]]=={"Y":[],"N":[]}
                            assert not any(record["id"] in group for groups in condition["refIds"].values() for group in groups)
                        assert all(record["id"] not in x["raw_ids"] for x in trace["derived_receipts"].values())
                else:assert "gap" not in item
            audited["records"]+=1
            audited["offers"]+=sum(expected.values())
            audited["multiple"]+=sum(expected.values())>1
            for bad in (dict(actual,questions=[]),dict(actual,record_id=""),dict(actual,record_digest="")):
                try:compare(cards[j],runs[j],record,bad)
                except ValueError:audited["refused"]+=1
                else:raise AssertionError("altered question offer")
            j+=1
        if sid=="prior15.14":
            assert out["audit"][-1]["channel"]=="clarification"
        assert history[-1]==end and out["stop"] in ("complete","unrecorded"),(sid,out["stop"])
        assert sorted(out["literature"],key=digest)==sorted(reference[sid],key=digest)
        display.update(inspect_display(sid,out,cards[end],runs[end]))
        if out["stop"]=="unrecorded":
            from v1_scopes import signature
            from v1_live import agenda
            questions=out["pending"]
            collisions.update(review(cards[end],runs[end],questions))
            assert questions and all(q["state"]=="U" and q["owners"] for q in questions)
            assert len({q["scope"] for q in questions})==len(questions)
            actual=Counter((q["key"],q["scope"],r["route"],digest(r["source"])) for q in questions for r in q["owners"])
            wanted=Counter((r["next"]["key"],digest([f,signature(r)]),r["route"],digest(e.source_locator(r["source"])))
                           for _,owners in agenda(runs[end]) for r in owners)
            assert actual==wanted
            for question in questions:
                row=index[question["key"]]
                for owner in question["owners"]:
                    note=owner["review"]
                    assert note["clinical_alias_authorized"] is False
                    assert note["key_status"]==row["status"] and note["scope_policy"]==row["policy"]
                    assert note["route_note"]==row["route_roles"].get(owner["route"])
                    labels["annotated" if note["route_note"] else "unspecified"]+=1
            for _,owners in agenda(runs[end]):
                for r in owners:
                    group,=[q for q in questions if q["scope"]==digest([f,signature(r)])]
                    assert group["assessment_frame"]==f
                    assert "witness" not in group["qualifiers"]
                    for field in ("phase","assessment","binding","value","exact_value","permitted_values"):
                        assert (field in r["next"])==(field in group["qualifiers"])
                        assert digest(group["qualifiers"].get(field))==digest(r["next"].get(field))
            pending.update(keys=len({q["key"] for q in questions}),scopes=len(questions),owners=sum(actual.values()))
        else:assert "pending" not in out
        count+=len(out["literature"])
    print("76 local evidence on offered questions",local76)
    assert local76==dict(event_without_relation=63,short_qi=1,vomiting=1)
    print("unverified scope (same assessment, same time, has ref)",unresolved_scope)
    assert unresolved_scope=={(False,False,False):12,(True,False,True):3,
                              (False,False,True):2,(True,True,True):1,
                              (True,False,False):3,(True,True,False):1}
    print("later trace evidence",linkage)
    print("233 explicit documentary links per ambiguous question",refs233)
    print("unresolved evidence",gaps_seen)
    assert gaps_seen==dict(ambiguous_row=9,state_only=15,not_in_derived_receipts=65,no_verified_reference=22)
    assert sum(linkage.values())==1079
    print("operator provenance",audited)
    assert audited["records"]==808 and audited["refused"]==2424
    print("route notes",labels)
    assert sum(labels.values())==156
    check(collisions)
    print("pending by session",pending)
    assert used==set(issued) and used
    print("distinct Lean packets verified",len(used))
    print("display audit",display)
    print("guided stops",stops,"unknown",unknown,"literary rows",count,flush=True)
    assert stops==dict(complete=74,unrecorded=54) and count==134
