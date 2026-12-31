"""Bind a complete set of pending spans to an independently pinned snapshot."""
from hashlib import sha256
import json

def stamp(rows):
    return sha256(json.dumps(sorted(rows),sort_keys=True,ensure_ascii=False,
        separators=(",",":"),allow_nan=False).encode()).hexdigest()

def checked(rows,expected):
    frozen=tuple(tuple(r) for r in rows)
    if len({r[0] for r in frozen})!=len(frozen) or stamp(frozen)!=expected:
        raise ValueError("pending key/route/position snapshot changed")
    return frozen

def controls():
    if not __debug__:raise SystemExit("assertions required")
    a=["a","001",1,"test",0,1,"x"]
    b=["b","001",1,"test",2,3,"y"]
    pin=stamp([a,b])
    assert checked([b,a],pin)==(tuple(b),tuple(a))
    for rows in [[a],[a,a],[a,b,b],[a[:4]+b[4:],b],[a[:4]+b[4:],b[:4]+a[4:]]]:
        try:checked(rows,pin)
        except ValueError:continue
        raise AssertionError("unchecked replacement")
    print("reorder preserved; five set and cross-key changes rejected")

if __name__=="__main__":
    controls()
