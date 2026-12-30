"""Independent identity and temporal eligibility checks for cited records, not clinical approval."""
from collections import Counter
from p2_snapshot import owners

def references(row):
    t=row.get("source_trace") or row
    if row["route"]=="034":
        for key in ("provenance","historical_provenance"):
            for x in t.get(key,[]):yield x["owner"]
    elif row["route"]=="104":
        for x in t.get("scope_audit",{}).get("trace",[]):yield from x["source_receipt_ids"]
    elif row["route"]=="315":yield from t.get("input_record_ids",[])
    else:yield from owners(row)

def eligible(f,x):
    return (x["case"]==f["case"] and x["course"]==f["course"] and
            type(x["at"]) is int and type(x["visible"]) is int and
            0<=x["at"]<=x["visible"]<=f["cutoff"] and x["state"] in ("Y","N"))

def scope_audit(cards,runs):
    counts=Counter()
    rejected=Counter()
    for card,run in zip(cards,runs,strict=True):
        records={x["id"]:x for x in card["records"]}
        assert len(records)==len(card["records"])
        f=card["frame"]
        for row in run["results"]:
            route=row["route"]
            if route in ("104","315"):
                t=row.get("source_trace") or row
                check=valid104 if route=="104" else valid315
                assert check(card,t), (route,len(records))
                if row.get("candidate"):
                    from copy import deepcopy
                    wanted=("F_before_L","H_before_selected_A") if route=="104" else (
                        "post_dose_review","persisting_diarrhea","reversal","pulse_capture",
                        "pulse_absent","dry_retching","vexation")
                    for key in wanted:
                        wrong=deepcopy(card)
                        x,=[x for x in wrong["records"] if x["key"]==key]
                        x["ref"]=next(a["id"] for a in wrong["records"] if a["id"] not in (x["id"],x["ref"]))
                        assert not check(wrong,t),key
                        if route=="104":
                            x["ref"]=records[x["id"]]["ref"]
                            x["value"]="before|"+x["ref"]
                            assert not check(wrong,t),key
            if route=="034":
                t=row["source_trace"]
                assert valid34(card,t)
                if row.get("candidate"):
                    from copy import deepcopy
                    assert len(t["historical_provenance"])==6
                    for group in ("provenance","historical_provenance"):
                        for i,p in enumerate(t[group]):
                            bad=deepcopy(t)
                            bad[group][i]["owner"]=t[group][(i+1)%len(t[group])]["owner"]
                            assert not valid34(card,bad)
                    swapped=deepcopy(t)
                    swapped["historical_provenance"][0]["owner"],swapped["historical_provenance"][1]["owner"]=(
                        t["historical_provenance"][1]["owner"],t["historical_provenance"][0]["owner"])
                    assert not valid34(card,swapped)
            for uid in references(row):
                x=records[uid]
                if not eligible(f,x):rejected[route]+=1
                counts[route]+=1

                if counts[route]==1:
                    for delta in (dict(case=x["case"]+"!"),dict(course=x["course"]+"!"),
                                  dict(visible=f["cutoff"]+1),dict(at=x["visible"]+1),
                                  dict(at=True),dict(state="U")):
                        assert not eligible(f,dict(x,**delta)),route
                    assert eligible(f,dict(x,visible=f["cutoff"]))
    assert not rejected and len(counts)==15 and sum(counts.values())==5828
    print("15 routes, 5828 referenced occurrences, 90 scope controls")

def valid34(card,t):
    """Verify the selected earlier assessment -> treatment -> current links."""
    f=card["frame"]
    records={x["id"]:x for x in card["records"]}
    current=t.get("provenance",[])
    history=t.get("historical_provenance",[])
    if not current and not history:return True
    ids=[p["owner"] for p in current+history]
    if len(ids)!=len(set(ids)) or not set(ids)<=records.keys():return False
    anchors=[records[p["owner"]] for p in current if p["key"]=="prior_pattern"]
    events=[records[p["owner"]] for p in current if p["key"]=="actual_purge"]
    if len(events)!=1 or len(anchors)>1:return False
    b=events[0]
    if b["ref"] not in records:return False
    a=records[b["ref"]]
    if anchors and anchors[0]!=a:return False
    if not anchors and t.get("candidate"):return False
    if not (a["key"]=="previous_assessment_anchor" and a["assessment"] and
            a["assessment"]!=f["assessment"] and a["ref"] is None and
            b["key"]=="actual_purgation" and b["ref"]==a["id"] and b["assessment"]=="" and
            a["at"]<b["at"]<f["at"] and a["visible"]<=b["at"] and b["visible"]<=f["at"]):return False
    for p in history:
        x=records[p["owner"]]
        if (x["key"],x["at"],x["visible"],x["ref"],x["assessment"])!=(
            p["key"],p["at"],p["visible"],a["id"],a["assessment"]):return False
        if x["at"]!=a["at"] or x["visible"]>b["at"]:return False
    for p in current:
        x=records[p["owner"]]
        k=p["key"]
        if (x["at"],x["visible"],x["ref"])!=(p["record_at"],p["record_visible"],p["direct_ref"]):return False
        if k=="prior_pattern":deps=[y["owner"] for y in history]
        elif k=="actual_purge":deps=[a["id"]]
        else:
            ref=None if k=="solar_context" else b["id"]
            if (x["key"],x["assessment"],x["at"],x["ref"])!=(k,f["assessment"],f["at"],ref):return False
            if p["seen_assessment"]!=f["assessment"]:return False
            deps=[] if ref is None else [ref]
        if sorted(p["refIds"])!=sorted(deps):return False
    return True

# Check the shape of the frozen cohort, not a new medical rule.
def valid104(card,t):
    inv={x["id"]:x for x in card["records"]}
    f=card["frame"]
    edges={"F_before_L":("actual_afternoon_tidal_fever","actual_mild_diarrhea"),
           "H_before_selected_A":("actual_ingestion_xiaochaihu","selected_posterior_assessment")}
    for item in t.get("scope_audit",{}).get("trace",[]):
        p=item["projected"]
        ids=item["source_receipt_ids"]
        if not ids or len(ids)!=len(set(ids)) or not set(ids)<=inv.keys():return False
        xs=[inv[i] for i in ids]
        slot=p["slot"]
        if (p["patient"],p["episode"],p["assessment"])!=(f["case"],f["course"],f["assessment"]):return False
        if p["visible"]!=max([p["at"]]+[x["visible"] for x in xs]):return False
        if any(x["assessment"]!=f["assessment"] for x in xs):return False
        if slot not in edges:
            if len(xs)!=1 or item["classification"]!="retained_original_polarity":return False
            if (slot,p["at"],p["state"])!=tuple(xs[0][k] for k in ("key","at","state")):return False
        else:
            if item["classification"]!="derived_relation_about_selected_witnesses":return False
            l,r=edges[slot]
            by={x["key"]:x for x in xs}
            if len(xs)!=3 or set(by)!={slot,l,r}:return False
            edge=by[slot]
            if edge["ref"]!=by[l]["id"] or edge["value"]!="before|"+by[r]["id"]:return False
            if p["at"]!=f["at"] or p["state"]!=edge["state"]:return False
    return True

def valid315(card,t):
    f=card["frame"]
    ids=t.get("input_record_ids",[])
    if len(ids)!=len(set(ids)):return False
    xs=[x for x in card["records"] if x["id"] in ids]
    by={x["key"]:x for x in xs}
    if len(xs)!=len(ids) or len(by)!=len(xs):return False
    links=dict(post_dose_review="prior_actual_treatment",persisting_diarrhea="early_diarrhea",
               reversal="post_dose_review",pulse_capture="post_dose_review",pulse_absent="pulse_capture",
               dry_retching="post_dose_review",vexation="post_dose_review")
    for k,parent in links.items():
        if k not in by:continue
        x=by[k]
        if parent not in by or x["ref"]!=by[parent]["id"] or x["assessment"]!=f["assessment"]:return False
        if "prior_actual_treatment" not in by or not by["prior_actual_treatment"]["at"]<x["at"]<=f["at"]:return False
        if k=="pulse_absent" and x["at"]!=by[parent]["at"]:return False
    return True
