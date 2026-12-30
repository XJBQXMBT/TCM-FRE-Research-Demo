"""Bind replay seeds and complete frame order to an independently stored local root."""
from plan_data import *
from hashlib import sha256
def fingerprint(f):
    return sha256(json.dumps(f,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def receipt(key,s):
    h=fingerprint(["synthetic-v1",key,s["initial"],len(s["frames"])])
    for i,f in enumerate(s["frames"]):h=fingerprint([h,i,fingerprint(f)])
    return h
def root(items):
    return fingerprint([(k,receipt(k,s)) for k,s in items])
PIN="1cba667bae7eb722385aea778cd110fe8f2a036f29d5484a4b6df262644ed354"
def check(items,expected=PIN):
    snapshot=tuple(items)
    if expected!=root(snapshot):raise ValueError("wrong replay bundle")
    return snapshot
if __name__=="__main__":
    from trace_console import sessions
    snapshot=check(sessions())
    expected=PIN
    print(expected)
    rejected=0
    for key,s in snapshot:
        f=s["frames"]
        ref=receipt(key,s)
        for modified in (dict(s,initial=dict(s["initial"],seed=[])),dict(s,frames=f[:-1]),dict(s,frames=f+[f[-1]])):
            if receipt(key,modified)==ref:raise ValueError(key)
            rejected+=1
    print(rejected)
