"""Operator-only question provenance. An offer does not prove use or approval."""
from copy import deepcopy
from p2_space import digest
from v1_live import agenda,e,signature

def offered(card,frame,records):
    record,=records
    key=record["key"]
    refs=[]
    for _,owners in agenda(frame):
        for row in owners:
            q=row["next"]
            if q["key"]!=key:continue
            refs.append(dict(route=row["route"],source=e.source_locator(row["source"]),
                             question=q.get("text",key),scope=digest([card["frame"],signature(row)]),
                             qualifiers={k:q[k] for k in ("phase","assessment","binding","value","exact_value","permitted_values") if k in q}))
    if not refs:raise ValueError("record has no offered question")
    return deepcopy(dict(key=key,record_id=record["id"],record_digest=digest(record),
                         assessment_frame=card["frame"],questions=sorted(refs,key=digest)))

def compare(card,frame,record,report):
    if digest(offered(card,frame,[record]))!=digest(report):
        raise ValueError("operator question provenance mismatch")

COMMON233=frozenset(("yangming","self_sweat","urine","judgment","hard","urge"))

def pending233(row,card):
    """Common questions precede documentary selection. No per-record receipt here."""
    from p2_snapshot import states233
    trace=row["source_trace"]
    states=states233(card)
    if states!=trace["states"]:raise ValueError("state reconstruction mismatch")
    if trace["section"]!="233" or trace["outlets"]!=[] or trace["formal"] is not False:
        raise ValueError("unexpected documentary selection")
    if any(x is not None for x in (trace["formula_candidate"],trace["candidate"],
                                  row["candidate"],row["documentary_outlet"])):
        raise ValueError("premature documentary claim")
    question=row["next"]
    if row["status"]!="ask" or trace["status"]!="ask" or trace["next"]!=question or not question:
        raise ValueError("wrong pending question")
    key=question["key"]
    if key not in COMMON233 or states[key]!="U" or row["state"]!="U":
        raise ValueError("not an unanswered common observation")
    return states

def documentary_links(rows,record,card):
    """Return explicit positive documentary receipt links only, never choose an outlet."""
    from p2_snapshot import states233,SELECTORS233
    expected=states233(card)
    ids={"song233_honey_external":{"honey_text"},
         "song233_pig_material_appendix":{"pig_material","pig_heading"}}
    common=COMMON233
    links=[]
    seen=set()
    for row in rows:
        trace=row["source_trace"]
        if trace["states"]!=expected:raise ValueError("wrong section 233 states")
        lanes=trace["outlets"]
        if len(lanes)!=2 or {x["endpoint_id"] for x in lanes}!=set(ids):
            raise ValueError("ambiguous endpoint identity")
        for candidate in lanes:
            if candidate["treated"] is not False or candidate["named_formula"] is not False:
                raise ValueError("non-documentary use")
            anchors=[a["location"] for a in candidate["anchors"]]
            for selector,location in SELECTORS233.items():
                if anchors.count(location)!=int(selector in ids[candidate["endpoint_id"]]):
                    raise ValueError("wrong documentary selector")
            question=candidate.get("next")
            if question and question["key"] not in common|ids[candidate["endpoint_id"]]:
                raise ValueError("foreign documentary question")
        lane,=[x for x in lanes if (x["status"],x.get("outlet"),x.get("next"))==
               (row["status"],row.get("documentary_outlet"),row.get("next"))]
        if lane["endpoint_id"] in seen:raise ValueError("duplicate endpoint")
        seen.add(lane["endpoint_id"])
        if lane["outlet"]!=row["documentary_outlet"] or lane["status"]!=row["status"]:
            raise ValueError("wrong documentary role")
        if not lane["outlet"]:continue
        if lane["anchors"]!=row["source"].get("anchors"):raise ValueError("wrong documentary anchors")
        ep=lane["endpoint_id"]
        refs=lane["receipt_ids"]
        if set(refs)!=common|ids[ep]:raise ValueError("foreign documentary key")
        for key,values in refs.items():
            qualified=[x["id"] for x in card["records"] if x["key"]==key and
                       states233(dict(card,records=[x]))[key]=="Y"]
            if sorted(values)!=sorted(qualified):raise ValueError("wrong documentary receipt set")
            if expected[key]!="Y":raise ValueError("unconfirmed documentary key")
            if record["id"] in values:
                if key!=record["key"]:raise ValueError("foreign documentary record")
                links.append(ep)
    return sorted(links)

def condition76(row,record,card):
    """Expose local evidence only, without asserting derivation or applicability."""
    from p2_scoped_refs import eligible
    key=record["key"]
    event={"actual_sweating_procedure":"sweat","actual_emesis_procedure":"emesis",
           "actual_purgation_procedure":"purge"}.get(key)
    observation={"observed_short_qi":"short_qi","actual_vomiting":"vomiting"}.get(key)
    name=event or observation
    if not name:return None
    cond=row["source_trace"]["conditions"].get(name)
    if not cond:return None
    uid=record["id"]
    f=card["frame"]
    if not eligible(f,record) or record["ref"] is not None:return None
    if event:
        if record["state"]!="Y" or record["value"]!="documented_completed":return None
        if cond["state"]=="U" and cond["events"].get(uid)=={"Y":[],"N":[]}:
            return dict(condition=name,kind="event_without_relation",state="U")
    elif (record["assessment"]==f["assessment"] and record["at"]==f["at"]
          and record["value"]=="direct_observation" and [uid] in cond["refIds"][record["state"]]):
        return dict(condition=name,kind="local_observation",state=cond["state"])
    return None

def following(card,frame,record,report):
    """Read the subsequent verifier frame. Never infer use from the prompt or a state change."""
    from p2_snapshot import embedded,EVENT,bound_event,bound_raw
    from p2_scoped_refs import references
    if report["record_digest"]!=digest(record) or report["record_id"]!=record["id"]:
        raise ValueError("wrong offered observation")
    if digest(card["frame"])!=digest(report["assessment_frame"]):raise ValueError("wrong assessment")
    match=[x for x in card["records"] if x["id"]==record["id"]]
    if len(match)!=1 or digest(match[0])!=digest(record):raise ValueError("unbound observation")
    result=[]
    for question in report["questions"]:
        route=question["route"]
        rows=[r for r in frame["results"] if r["route"]==route and
              digest(e.source_locator(r["source"]))==digest(question["source"])]
        item=dict(route=route,scope=question["scope"],match_count=len(rows),trace="unresolved")
        common_states=None
        if route=="233" and rows:
            from p2_snapshot import states233
            values={v for k,v in states233(card).items() if k in COMMON233}
            if values=={"U"} or values=={"Y","U"}:
                if len(rows)!=1:raise ValueError("premature documentary branching")
                common_states=pending233(rows[0],card)
        if len(rows)==1:
            row=rows[0]
            item.update(state=row["state"],next_key=(row.get("next") or {}).get("key"))
            uid=record["id"]
            if route.startswith("bulk-"):
                field={"Y":"positiveIds","N":"negativeIds"}[record["state"]]
                if any(s["key"]==record["key"] and uid in s[field] for s in row["slots"]):
                    item["trace"]="signed_slot"
            elif uid in references(row):
                item["trace"]="owner_reference"
            else:
                for x in embedded(row.get("source_trace")):
                    if set(x)==EVENT:
                        if route in ("r29_2","r29_4") and x["uid"]==uid and bound_event(x,card,e.old15().external_modules()["029"]):
                            item["trace"]="event_link"
                    elif x["id"]==uid and bound_raw({uid:digest(record)},route,x):
                        item["trace"]="raw_present"
        if route=="233" and len(rows)>1:
            item["documentary_refs"]=documentary_links(rows,record,card)
        if item["trace"]=="unresolved":
            # An unavailable or nonunique ID never implies rejection or acceptance.
            if not rows:item["gap"]="no_matching_row"
            elif len(rows)>1:item["gap"]="ambiguous_row"
            elif route=="233":
                from p2_snapshot import states233
                states=common_states or states233(card)
                if states!=(rows[0].get("source_trace") or rows[0])["states"]:
                    raise ValueError("state reconstruction mismatch")
                item["gap"]="state_only"
                item["reconstructed_state"]=states.get(record["key"])
            elif route in ("r76_5","r76_7","r76_8"):
                item["gap"]="not_in_derived_receipts"
                item["local_condition"]=condition76(rows[0],record,card)
            else:item["gap"]="no_verified_reference"
        result.append(item)
    return result
