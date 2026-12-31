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
        if item["trace"]=="unresolved":
            # An unavailable or nonunique ID never implies rejection or acceptance.
            if not rows:item["gap"]="no_matching_row"
            elif len(rows)>1:item["gap"]="ambiguous_row"
            elif route=="233":
                from p2_snapshot import states233
                states=states233(card)
                if states!=(rows[0].get("source_trace") or rows[0])["states"]:
                    raise ValueError("state reconstruction mismatch")
                item["gap"]="state_only"
                item["reconstructed_state"]=states.get(record["key"])
            elif route in ("r76_5","r76_7","r76_8"):
                item["gap"]="not_in_derived_receipts"
            else:item["gap"]="no_verified_reference"
        result.append(item)
    return result
