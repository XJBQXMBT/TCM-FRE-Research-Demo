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

RAW=frozenset("assessment at case course id key ref state value visible".split())
EVENT=frozenset("assessment at case course event key role source uid value visible".split())
def embedded(x):
    if isinstance(x,dict):
        if "course" in x and ("key" in x or "id" in x):
            if set(x) not in (RAW,RAW|{"section"},EVENT):raise ValueError("unknown trace schema")
            yield x
        else:
            for v in x.values():yield from embedded(v)
    elif isinstance(x,list):
        for v in x:yield from embedded(v)

def bound_raw(inventory,route,x):
    if "section" in x and not x["section"]==route=="393":return False
    return inventory.get(x["id"])==digest({k:x[k] for k in RAW})

def bound_event(x,card,mod):
    from hashlib import sha256
    matches=[o for o in card["records"] if o["id"]==x["uid"]]
    if len(matches)!=1:return False
    o=matches[0]
    phase,=[p for p,keys in zip(mod.ORDER,mod.KEYSETS,strict=True) if o["key"] in keys]
    key,role=mod.SRC_BY_KEY[o["key"]]
    assessment=o["assessment"]
    event=None
    if phase in ("gui","gan"):
        event=assessment
        assessment=f"private-{phase}-"+sha256(event.encode()).hexdigest()
    if phase in ("post","follow"):event=o["ref"]
    f=card["frame"]
    if o["course"]!=f["course"] or o["case"]!=f["case"] or o["visible"]>f["cutoff"]:return False
    return digest(x)==digest(dict(uid=o["id"],source=mod.S.SOURCE,case=o["case"],
        course=o["course"],assessment=assessment,event=event,role=role,key=key,
        value=o["state"],at=o["at"],visible=o["visible"]))

def trace_audit(cards,runs):
    from v1_live import e
    mod=e.old15().external_modules()["029"]
    event_routes=set()
    seen=set()
    checked=set()
    hits=events=0
    for card,frame in zip(cards,runs,strict=True):
        inventory={x["id"]:digest(x) for x in card["records"]}
        assert len(inventory)==len(card["records"])
        for r in frame["results"]:
            route=r["route"]
            if route.startswith("bulk-"):continue
            seen.add(route)
            for x in embedded(r.get("source_trace")):
                if set(x)==EVENT:
                    assert route in ("r29_2","r29_4"),route
                    assert bound_event(x,card,mod),route
                    if route not in event_routes:
                        for field in EVENT:
                            assert not bound_event(dict(x,**{field:"foreign"}),card,mod)
                        event_routes.add(route)
                    events+=1
                    continue
                if not bound_raw(inventory,route,x):raise ValueError(("unbound",route))
                if route not in checked:
                    for field in ("course","case","assessment","id","ref","visible","section"):
                        assert not bound_raw(inventory,route,dict(x,**{field:"foreign"}))
                hits+=1
                checked.add(route)
    assert (hits,len(checked),len(seen),events)==(3802,53,69,1284)
    print("raw trace occurrences",hits,"routes",len(checked),"of",len(seen),
          "event fields verified",events,sorted(event_routes),"no raw",sorted(seen-checked))

def owners(row):
    if row.get("research_generation") not in {"scoped-temporal-"+s for s in ("gstage","gobjects","g147","gafter","g076")}:return
    trace=row.get("source_trace") or {}
    if not isinstance(trace,dict):return
    for item in trace.get("provenance",{}).values():
        for field in ("owners","owner_receipts","original_ids","original_receipt_ids"):
            if field in item:yield from item[field]
    for item in trace.get("derived_receipts",{}).values():
        yield from item.get("raw_ids",[])

def owners_audit(cards,runs):
    from collections import defaultdict
    stats=defaultdict(Counter)
    ledger=[]
    for card,frame in zip(cards,runs,strict=True):
        ids={x["id"] for x in card["records"]}
        for row in frame["results"]:
            selected=list(owners(row))
            if selected:ledger.append([row["route"],digest(card),sorted(selected)])
            for uid in selected:
                stats[row["route"]][uid in ids]+=1
    assert len(stats)==12 and sum(c[True] for c in stats.values())==5629
    assert all(c[False]==0 for c in stats.values())
    print("owner references",len(ledger),digest(ledger))
    pin="06409b44e3874a9d7f6afc3b1add3af4e5a992f9b4dbf5475797f3f0daea379f"
    assert len(ledger)==271 and digest(ledger)==pin
    assert digest(ledger[:-1])!=pin
    altered=deepcopy(ledger)
    refs=next(ids for _,_,ids in altered if len(set(ids))>1)
    refs[0]=refs[-1]
    assert digest(altered)!=pin

SELECTORS233=dict(honey_text="Song:C3:L234[39,46)",pig_material="Song:C3:L234[52,56)",
                   pig_heading="Song:C4:L234[108,112)")

def states233(card):
    f=card["frame"]
    selectors=SELECTORS233
    keys=set("yangming self_sweat urine judgment hard urge".split())|set(selectors)
    seen={k:set() for k in keys}
    for x in card["records"]:
        k=x["key"]
        if k not in keys or x["ref"] is not None or x["value"]!=selectors.get(k):continue
        if x["visible"]>f["cutoff"] or any(x[j]!=f[j] for j in ("case","course","at","assessment")):continue
        seen[k].add(x["state"])
    return {k:"C" if len(v)>1 else next(iter(v),"U") for k,v in seen.items()}

def other_audit(cards,runs):
    counts=Counter()
    for card,frame in zip(cards,runs,strict=True):
        inv={x["id"]:x for x in card["records"]}
        for row in frame["results"]:
            r=row["route"]
            t=row.get("source_trace") or row
            if r=="233":
                assert states233(card)==t["states"]
                counts[r]+=1
            if r=="315":
                for uid in t.get("input_record_ids",[]):
                    assert uid in inv
                    counts[r]+=1
            if r=="104":
                for x in t.get("scope_audit",{}).get("trace",[]):
                    assert set(x["source_receipt_ids"])<=inv.keys()
                    counts[r]+=len(x["source_receipt_ids"])
            if r=="034":
                for x in t.get("provenance",[])+t.get("historical_provenance",[]):
                    assert x["owner"] in inv
                    counts[r]+=1
    print("other",counts)
    assert dict(counts)=={"034":84,"104":60,"315":55,"233":36}
    # Synthetic controls for selector source, visibility, reference and conflict.
    f=dict(case="A",course="B",assessment="C",at=1,cutoff=2)
    a=dict(case="A",course="B",assessment="C",at=1,visible=2,ref=None,key="pig_heading",
           value="Song:C4:L234[108,112)",state="Y")
    def state(*obs):return states233(dict(frame=f,records=obs))["pig_heading"]
    assert state(a)=="Y" and state(a,dict(a,state="N"))=="C" and state()=="U"
    for wrong in (dict(value="Song:C3:L234[108,112)"),dict(course="foreign"),
                  dict(assessment="foreign"),dict(visible=3),dict(ref="alien")):
        assert state(dict(a,**wrong))=="U"

def level(row):
    r=row["route"]
    t=row.get("source_trace") or {}
    if r.startswith("bulk-"):return "槽位与快照"
    if r=="233":return "外治状态重算"
    if any(owners(row)):return "时序引用组"
    if r=="034" and (t.get("provenance") or t.get("historical_provenance")):return "前评与事件链"
    if r=="315" and t.get("input_record_ids"):return "处置后评引用链"
    if r=="104" and any(x["source_receipt_ids"] for x in row["scope_audit"]["trace"]):return "阶段关系端点"
    if any(set(x)>=RAW for x in embedded(t)):return "原记录字段"
    return "缺关联"

def render_levels(entries):
    groups={}
    for key,sid,route,role,tag in entries:
        groups.setdefault((key,route,role,tag),set()).add(sid)
    head=["# 冻结出口的输入快照核验","",
          "按母项、路线、角色与检查方式分组。时序引用组核对当帧归属、患者、病程、时间及多记录端点绑定，不证明选证充分或医学语义正确；原记录字段仅核对已有引用，不证明无遗漏。外治不计具名。无医学授权。","",
          "|母项|路线|角色|核对方式|会话数|","|---|---|---|---|---|"]
    for k,v in sorted(groups.items()):head.append("|"+"|".join((*k,str(len(v))))+"|")
    print("levels",Counter(k[-1] for k in groups),"groups",len(groups))
    return "\n".join(head)+"\n"
