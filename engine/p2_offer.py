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
