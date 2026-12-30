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
