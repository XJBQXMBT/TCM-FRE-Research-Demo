"""Check every declared receipt against the input saved before Lean execution."""
from collections import Counter
from copy import deepcopy
from p2_space import digest

def verify(card,row,rule):
    if row["route"]!="bulk-"+rule["id"]:raise ValueError("route")
    slots={s["key"]:s["value"] for s in rule["slots"]}
    if sorted(slots)!=sorted(s["key"] for s in row["slots"]):raise ValueError("slot inventory")
    frame=card["frame"]
    expected=[]
    for x in card["records"]:
        k=x["key"]
        if k not in slots or type(x["value"])!=type(slots[k]) or x["value"]!=slots[k]:continue
        if any(x[t]!=frame[t] for t in ("case","course","assessment","at")):continue
        if x["visible"]<=frame["cutoff"] and x["ref"] is None:expected.append(x)
    if len(set(x["id"] for x in expected))!=len(expected):raise ValueError("duplicate id")
    if Counter(map(digest,expected))!=Counter(map(digest,row["source_trace"])):raise ValueError("trace")
    for s in row["slots"]:
        for sign,field in (("Y","positiveIds"),("N","negativeIds")):
            ids=sorted(x["id"] for x in expected if x["key"]==s["key"] and x["state"]==sign)
            if ids!=sorted(s[field]):raise ValueError("signed ids")
    return len(expected)

def audit(cards,runs,rules):
    by_route={"bulk-"+r["id"]:r for r in rules}
    seen=set()
    counts=Counter()
    challenged=set()
    for card,frame in zip(cards,runs,strict=True):
        expected={route for route,r in by_route.items() if set(r["cues"]).intersection(card["seed"])}
        rows=[r for r in frame["results"] if r["route"] in by_route]
        if sorted(expected)!=sorted(r["route"] for r in rows):raise ValueError("route inventory")
        for row in rows:
            route=row["route"]
            counts["observations"]+=verify(card,row,by_route[route])
            if route not in challenged and row["source_trace"]:
                for mode in ("omit","course","id","duplicate"):
                    bad=deepcopy(row)
                    if mode=="omit":bad["slots"].pop()
                    if mode=="course":bad["source_trace"][0]["course"]="foreign"
                    if mode=="id":bad["slots"][0]["positiveIds"].append("foreign")
                    if mode=="duplicate":bad["source_trace"].append(bad["source_trace"][0])
                    try:verify(card,bad,by_route[route])
                    except ValueError:counts["rejected"]+=1
                    else:raise AssertionError((route,mode))
                challenged.add(route)
            seen.add(route)
            counts["rows"]+=1
            counts["slots"]+=len(row["slots"])
    assert seen==set(by_route) and len(seen)==43
    print("declared snapshots",len(seen),counts,flush=True)
    assert challenged==seen,seen-challenged
