"""Only the verifier constructs prompts. No model-supplied routing or time."""
import hashlib,json
from v1_live import reply,signature,agenda,select_current,e

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,
        separators=(",",":"),allow_nan=False).encode()).hexdigest()

def declared_owner(card,row):
    from v1_live import rs
    matches=[rule for rule in rs if "bulk-"+rule["id"]==row["route"]]
    if len(matches)!=1 or not isinstance(row.get("source"),dict):return False
    rule=matches[0]
    if digest(e.source_locator(row["source"]))!=digest(e.source_locator(rule["source"])):return False
    q=row["next"]
    slots=[s for s in rule["slots"] if s["key"]==q["key"]]
    if len(slots)!=1:return False
    slot=slots[0]
    expected=dict(key=slot["key"],text=slot["ask"],phase="CURRENT",
                  assessment=card["frame"]["assessment"],value=slot["value"],
                  evidence_role=slot["role"],reason="missing",witness=slot["span"])
    return row["state"]=="U" and digest(q)==digest(expected)

class NeedsStructure(ValueError):pass

def independent_prompt(card,frame,seen):
    if any(r["state"] in ("C","X") for r in frame["results"]):
        raise ValueError("先澄清冲突或分歧")
    if card["frame"]["at"]>card["frame"]["cutoff"]:raise ValueError("评估晚于截止")
    pending=agenda(frame)
    # A non-equivalent owner blocks the key, not all independent questions.
    signatures={}
    for _,rows in pending:
        for owner in rows:
            signatures.setdefault(owner["next"]["key"],set()).add(signature(owner))
    independent=[(state,rows) for state,rows in pending
                 if len(signatures[rows[0]["next"]["key"]])==1]
    r,_=select_current(card,independent,seen)
    if not r:raise NeedsStructure("需结构化事件或无待补项")
    q=r["next"]
    owners=[o for _,rows in pending for o in rows if o["next"]["key"]==q["key"]]
    if len(owners)>1 and not all(declared_owner(card,o) for o in owners):
        raise ValueError("共同问题与声明式来源不一致")
    for o in owners:
        reply(card,o,"U")
        if signature(o)!=signature(r):raise ValueError("同键限定不同，须逐条复核")
    sources=sorted([(o["route"],e.source_locator(o["source"]),o["next"].get("witness"))
                    for o in owners],key=digest)
    return dict(token=digest([card,signature(r),sources]),question=q["text"],
                key=q["key"],sources=sources),r

def prompt(card,frame,seen):
    try:return independent_prompt(card,frame,seen)
    except NeedsStructure:
        if any(r["state"] in ("C","X") for r in frame["results"]) or card["frame"]["at"]>card["frame"]["cutoff"]:raise
        from p2_current import checked
        pending=agenda(frame)
        candidates={}
        for _,rows in pending:
            for owner in rows:candidates.setdefault(owner["next"]["key"],[]).append(owner)
        for k,owners in candidates.items():
            r=checked(card,owners)
            if not r or signature(r) in seen:continue
            sources=sorted([(o["route"],e.source_locator(o["source"]),o["next"].get("witness"))
                            for o in owners],key=digest)
            token=digest([card,sorted(map(signature,owners)),sources])
            return dict(token=token,question=r["next"]["text"],key=k,sources=sources),r
        raise

def apply(card,frame,seen,answer):
    ticket,r=prompt(card,frame,seen)
    if not isinstance(answer,dict) or set(answer)!={"token","state"} or answer["token"]!=ticket["token"]:
        raise ValueError("过期或越权输入")
    return reply(card,r,answer["state"]),seen|{signature(r)},ticket
