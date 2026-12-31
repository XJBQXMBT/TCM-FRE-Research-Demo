"""Only these current slots use a null reference in both frozen adapters."""
from v1_live import e,reply

def pair(card,owners):
    if len(owners)!=2 or any(o["state"]!="U" for o in owners):return None
    r,t=sorted(owners,key=lambda o:not o["route"].startswith("bulk-"))
    q,b=r["next"],t["next"]
    f=card["frame"]
    k=q["key"]
    if (b["key"]!=k or q.get("value") is not None or q.get("phase")!="CURRENT"
        or q.get("assessment")!=f["assessment"] or set(q)!=set("key text phase assessment value evidence_role reason witness".split())):
        return None
    routes=(r["route"],t["route"])
    if routes==("bulk-xu113-013-r27_3","xu113-011-r23_7-both-readings"):
        if k not in {"taiyang_context","actual_fever","actual_cold_aversion","more_heat_than_cold"}:return None
        if set(b)!=set("binding key text phase reason".split()) or b["phase"]!="CURRENT":return None
        if type(b["binding"]) is not dict or set(b["binding"])!={"selected_day_group","explicit_complete_count","attacks_as_separate_event_ids"}:return None
    elif routes==("bulk-xu113-103-song-313-scope-v1","XU113-105-historical-adapter-v1"):
        if k not in {"independent_shaoyin_context","throat_pain_now"}:return None
        if set(b)!={"binding","key","text"} or type(b["binding"]) is not dict or set(b["binding"])!={"assessment","historical_event"}:return None
        if b["binding"]["assessment"]!=f["assessment"]:return None
    else:return None
    return r

def unique_record(card,record):
    from p2_space import digest
    if type(record.get("id")) is not str or not record["id"]:return False
    matches=[x for x in card["records"] if x["id"]==record["id"]]
    if len(matches)!=1:return False
    for row in (matches[0],record):
        if any(k in row and type(row[k]) is not int for k in ("at","visible")):return False
    return digest(matches[0])==digest(record)

def projected(card,key,record,mods):
    if not unique_record(card,record):return False
    if key in ("independent_shaoyin_context","throat_pain_now"):
        ps=mods["last"].prepare_public(card,"XU113-105")["packets"]
        return bool(ps) and all(any(x["slot"]==key and x["id"]==record["id"] and
            x["state"]==record["state"] for x in p["evidence"]) for p in ps)
    packet,meta=mods["early023"].plan(card)
    hits={x["projected"]["rule"] for x in meta["proof"]
          if x["record"]==record and x["projected"]["slot"]==key and
          x["projected"]["state"]==record["state"]}
    return bool(hits) and hits=={rule["id"] for rule in packet["rules"]}

def declared_projection(card,route,record):
    if not unique_record(card,record):return False
    from v1_live import rs
    rule,=[x for x in rs if "bulk-"+x["id"]==route]
    packet,bound=e.declared(rule,card)
    return bound.get(record["id"])==record and any(
        x["id"]==record["id"] and x["slot"]==record["key"] and
        x["rule"]==route and x["state"]==record["state"] for x in packet["evidence"])

def checked(card,owners):
    r=pair(card,owners)
    if not r:return None
    mods={name:m for name,_,m in e.temporal_registrations()}
    # Shape alone cannot establish that this is the binding for the supplied card.
    import json
    other=next(o for o in owners if o is not r)
    from p2_space import digest,declared_owner
    if not declared_owner(card,r):return None
    def same_location(row,expected):
        actual=row.get("source")
        return isinstance(actual,dict) and digest(e.source_locator(actual))==digest(e.source_locator(expected))
    q=other["next"]
    binding=q["binding"]
    if other["route"]=="xu113-011-r23_7-both-readings":
        if not same_location(other,mods["early023"].M["source"]):return None
        texts=[s["ask"] for s in mods["early023"].M["slots"] if s["key"]==q["key"]]
        if texts!=[q["text"]] or q["reason"]!="missing":return None
        expected=[mods["early023"].plan(card)[1]["binding"]]
    else:
        plan=mods["last"].prepare_public(card,"XU113-105")
        if not same_location(other,plan["source"]):return None
        texts=[s[2] for s in mods["last"].D["XU113-105"]["slots"] if s[0]==q["key"]]
        if texts!=[q["text"]]:return None
        expected=plan["bindings"]
        if len(expected)>1:
            traces=other.get("source_trace")
            if not isinstance(traces,list) or len(traces)!=len(expected):return None
            possible=[]
            for trace,bind,packet in zip(traces,expected,plan["packets"],strict=True):
                if trace.get("binding")!=bind:return None
                slots=trace.get("kernel",{}).get("slots",[])
                spec=packet["rules"][0]["slots"]
                if len(slots)!=len(spec):return None
                for slot,field in zip(slots,spec,strict=True):
                    if slot["key"]!=field["id"]:return None
                    for sign,ids in (("Y","positiveIds"),("N","negativeIds")):
                        wanted=[x["id"] for x in packet["evidence"] if x["slot"]==field["id"] and x["state"]==sign]
                        if slot.get(ids)!=wanted:return None
                if trace["state"]=="U" and trace.get("next")==other["next"]:
                    possible.append(bind)
            if len(possible)!=1:return None
            expected=possible
    def canonical(x):
        return json.dumps(x,sort_keys=True,allow_nan=False)
    if not expected or not any(canonical(binding)==canonical(x) for x in expected):
        return None
    for sign in ("Y","N"):
        updated=reply(card,r,sign)
        obs=updated["records"][-1]
        if not declared_projection(updated,r["route"],obs):return None
        if not projected(updated,obs["key"],obs,mods):return None
    return r
