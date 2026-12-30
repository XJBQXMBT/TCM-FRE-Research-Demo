"""Finite snapshot queue. IDs are session-local and must not cross evaluations."""
from v1_scopes import signature
from agenda import agenda
import json

def encode(frame,registry):
    blocks={}
    raw=[]
    for state,owners in agenda(frame):
        for r in owners:
            token=(signature(r),r["route"],json.dumps(r["source"],sort_keys=True))
            code=registry.setdefault(token,len(registry))
            raw.append(code)
            blocks[code]=r
    return raw,blocks

def pending(seen,raw):
    offered=set(seen)
    for k in raw:
        if k not in offered:
            offered.add(k)
            yield k

def snapshot(session):
    registry={}
    asked=[]
    for frame in session["frames"]:
        raw,blocks=encode(frame,registry)
        turn=list(pending(asked,raw))
        yield list(asked),raw,turn,blocks
        asked.extend(turn)
