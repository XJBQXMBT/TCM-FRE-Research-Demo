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
    bindings=Counter()
    rejected=Counter()
    for card,run in zip(cards,runs,strict=True):
        records={x["id"]:x for x in card["records"]}
        assert len(records)==len(card["records"])
        f=card["frame"]
        for row in run["results"]:
            check_groups(row,records,bindings)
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
    print("relations",bindings)
    assert len(bindings)==12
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

GROUPS={"gstage":("owners","relationships"),"gobjects":("original_ids","bindings"),
        "g147":("original_receipt_ids","qualified_participant_groups"),
        "gafter":("owner_receipts","qualified_reference_sets"),"g076":("raw_ids","groups")}

def groups(row):
    name=row.get("research_generation","").removeprefix("scoped-temporal-")
    if name not in GROUPS:return
    trace=row.get("source_trace") or {}
    field,group=GROUPS[name]
    for label,x in trace.get("derived_receipts" if name=="g076" else "provenance",{}).items():
        yield label,x[field],x[group],x.get("original_states")

def grouped(ids,parts,states,inv):
    if not parts or not all(parts):return False
    if len(set(ids))!=len(ids) or set(ids)!={i for part in parts for i in part}:return False
    if not set(ids)<=inv.keys():return False
    if states is not None and states!={i:inv[i]["state"] for i in ids}:return False
    return True

# Frozen replay contract only. Do not infer new medical equivalences.
PAIRS={
    "sweat_observation_precedes_assessment":"observed_spontaneous_sweat_event",
    "purgation_precedes_assessment":"actual_purgation_procedure",
    "sweat_precedes_assessment":"actual_sweating_procedure",
    "emesis_precedes_assessment":"actual_emesis_procedure",
    "relative_stage_at_current_review":"onset_of_same_literary_course",
    "observed_stool_hard":"selected_stool_event",
    "observed_stool_black":"selected_stool_event",
    "observed_stool_easily_passed":"selected_stool_event",
    "observed_pulse_deep":"selected_pulse_exam",
    "observed_pulse_tight":"selected_pulse_exam",
    "observed_hardness_at_selected_palpation":"selected_same_epigastric_palpation",
}

def linked(part,inv):
    keys=[inv[i]["key"] for i in part]
    chain=["actual_sweating_procedure","actual_purgation_procedure"]
    if len(part)==1:return True
    if len(part)==2:
        return PAIRS.get(keys[1])==keys[0] and inv[part[1]]["ref"]==part[0]
    if len(part)==4:return keys==chain+chain and part[:2]==part[2:]
    if len(part)!=3 or len(set(part))!=3:return False
    if keys==chain+["sweating_before_purgation"]:
        x=inv[part[2]]
        return x["ref"]==part[0] and x["value"] in ("before|"+part[1],"after|"+part[1])
    if keys==["onset_of_same_literary_course","relative_stage_at_actual_purgation","actual_purgation_procedure"]:
        x=inv[part[1]]
        return x["ref"]==part[2] and x["value"] in ("initial|"+part[0],"continued|"+part[0])
    return False

def check_groups(row,inv,stats):
    for label,ids,parts,states in groups(row):
        assert grouped(ids,parts,states,inv)
        for part in parts:
            assert linked(part,inv),(row["route"],label,len(part))
            if len(part)<2:continue
            stats[row["route"]]+=1
            wrong=list(part)
            wrong[-1]=wrong[0]
            assert not linked(wrong,inv)
            if len(part)==2:
                changed=dict(inv)
                changed[part[1]]=dict(inv[part[1]],ref=part[1])
                assert not linked(part,changed)

def roles(row):
    return sorted((label,sorted(ids),sorted(parts)) for label,ids,parts,_ in groups(row))

def role_audit(jobs,runs):
    from p2_space import digest
    entries=[]
    for sid,pos,answers in jobs:
        for r in runs[pos+len(answers)]["results"]:
            pairs=roles(r)
            if r.get("candidate") and pairs:
                assert any(len(p)>1 for _,_,ps in pairs for p in ps)
                entries.append((sid,r["route"],pairs))
    assert len(entries)==18 and len({r for _,r,_ in entries})==12
    pin="4ece31f445c82f2df7e0da89ecb3799fd487c28be0045aefa07fbe9f90139b09"
    assert digest(sorted(entries))==pin,digest(sorted(entries))
    for _,_,pairs in entries:
        idx=next(i for i,item in enumerate(pairs) if item[1:]!=pairs[0][1:])
        a,b=pairs[0],pairs[idx]
        pairs[0],pairs[idx]=(a[0],*b[1:]),(b[0],*a[1:])
        assert digest(sorted(entries))!=pin
        pairs[0],pairs[idx]=a,b
    print("18 temporal outlets match archived role bindings; 18 whole-group swaps rejected")

def compare_frame_roles(jobs,runs):
    from p2_space import digest
    stored=[]
    no_archive=[]
    for sid,pos,answers in jobs:
        for n in range(len(answers)+1):
            for row in runs[pos+n]["results"]:
                pairs=roles(row)
                if not pairs:continue
                key=(sid,n,row["route"])
                if sid=="prior15.34" and row["route"] in ("r165_1-bound-study","r76_8"):
                    no_archive.append((n,row["route"],row["state"]))
                else:stored.append((*key,pairs))
    print("historical roles",len(stored),digest(sorted(stored)),"historical state only",len(no_archive))
    assert len(stored)==253 and digest(sorted(stored))=="bec99d4a318d555627b8c2f15fa781b99f513aa9b55ddbacbef78b12488eaba1"
    assert sorted(no_archive)==sorted([(i,"r165_1-bound-study","U") for i in range(1,12)]+
                                      [(i,"r76_8","U") for i in range(5,12)])
