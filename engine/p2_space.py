"""Only the verifier constructs prompts. No model-supplied routing or time."""
import hashlib,json
from v1_live import reply,signature,agenda,select_current,e

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,
        separators=(",",":"),allow_nan=False).encode()).hexdigest()

def prompt(card,frame,seen):
    if any(r["state"] in ("C","X") for r in frame["results"]):
        raise ValueError("先澄清冲突或分歧")
    if card["frame"]["at"]>card["frame"]["cutoff"]:raise ValueError("评估晚于截止")
    pending=agenda(frame)
    r,_=select_current(card,pending,seen)
    if not r:raise ValueError("需结构化事件或无待补项")
    q=r["next"]
    owners=[o for _,rows in pending for o in rows if o["next"]["key"]==q["key"]]
    for o in owners:
        reply(card,o,"U")
        if signature(o)!=signature(r):raise ValueError("同键限定不同，须逐条复核")
    sources=sorted([(o["route"],e.source_locator(o["source"]),o["next"].get("witness"))
                    for o in owners],key=digest)
    return dict(token=digest([card,signature(r),sources]),question=q["text"],
                key=q["key"],sources=sources),r

def apply(card,frame,seen,answer):
    ticket,r=prompt(card,frame,seen)
    if not isinstance(answer,dict) or set(answer)!={"token","state"} or answer["token"]!=ticket["token"]:
        raise ValueError("过期或越权输入")
    return reply(card,r,answer["state"]),seen|{signature(r)},ticket
