"""Common observation, distinct rule polarity. Synthetic replay only."""
from v1_live import start,reply,rs,e,cat,shutil

keys=["taiyang_context","observed_neck_back_stiffness","actual_sweat","actual_wind_aversion"]
rules=[next(r for r in rs if r["id"]==rid) for rid in ("xu113-017-r14_1","xu113-026-r31_1")]
for idx,r in enumerate(rules):
    assert r["guard"]==["atom:"+keys[0],"atom:"+keys[1],"and","atom:"+keys[2]]+["not"]*idx+["and","atom:"+keys[3],"and"]
    assert all(slot["value"] is None for slot in r["slots"])
cards=[]
labels=[]
for k in keys:
    for state in "YNUC":
        for sweat in (("Y",) if k=="actual_sweat" else ("Y","N")):
            card=start(["项背强"])
            for key in keys:
                sign=state if key==k else sweat if key=="actual_sweat" else "Y"
                q=dict(key=key,phase="CURRENT",assessment=card["frame"]["assessment"],value=None)
                card=reply(card,dict(route="bulk-"+rules[0]["id"],state="U",next=q),sign)
            for r in rules:
                packet,bound=e.declared(r,card)
                assert list(bound.values())==card["records"]
            labels.append((k,state,sweat))
            cards.append(card)
from copy import deepcopy
original=deepcopy(cards)
frames=e.batch(cards,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
for (k,state,sweat),frame in zip(labels,frames,strict=True):
    got={r["route"]:r["state"] for r in frame["results"]}
    actual=[got["bulk-"+r["id"]] for r in rules]
    if k=="actual_sweat":
        expected=dict(Y=["Y","N"],N=["N","Y"],U=["U","U"],C=["C","C"])[state]
    else:
        expected=[state,"N"] if sweat=="Y" else ["N",state]
        if state=="C":expected=["C","C"]
    assert actual==expected,(k,state,sweat,actual,expected)
print(len(frames),"dual projections, opposite polarity preserved")

# Complete the 4^4 matrix, retaining the 28 targeted checks above.
from itertools import product
from collections import Counter
def vector(card):
    codes={frozenset():"U",frozenset("Y"):"Y",frozenset("N"):"N",frozenset("YN"):"C"}
    return tuple(codes[frozenset(r["state"] for r in card["records"] if r["key"]==k)] for k in keys)
matrix={vector(c):f for c,f in zip(cards,frames,strict=True)}
missing=[]
for v in product("YNUC",repeat=4):
    if v in matrix:continue
    card=start(["项背强"])
    for key,sign in zip(keys,v,strict=True):
        q=dict(key=key,phase="CURRENT",assessment=card["frame"]["assessment"],value=None)
        card=reply(card,dict(route="bulk-"+rules[0]["id"],state="U",next=q),sign)
    assert vector(card)==v
    missing.append(card)
refs={vector(c):deepcopy(c["records"]) for c in original+missing}
rest=e.batch(missing,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
matrix.update((vector(c),f) for c,f in zip(missing,rest,strict=True))
assert len(matrix)==256
counts=Counter()
for v,frame in matrix.items():
    got={r["route"]:r["state"] for r in frame["results"]}
    pair="".join(got["bulk-"+r["id"]] for r in rules)
    def expected(required):
        if "C" in v:return "C"
        if any(x!="U" and x!=y for x,y in zip(v,required,strict=True)):return "N"
        return "U" if "U" in v else "Y"
    assert pair==expected("YYYY")+expected("YYNY"),(v,pair)
    counts[pair]+=1
assert counts["YN"]==counts["NY"]==1 and counts["YY"]==0
print("complete polarity matrix",counts)

def signed(frame,reference):
    pairs=[]
    for rule in rules:
        result,=[x for x in frame["results"] if x["route"]=="bulk-"+rule["id"]]
        slots=result["slots"]
        if sorted(x["key"] for x in slots)!=sorted(keys):return False
        trace=result["source_trace"]
        if len({x["id"] for x in trace})!=len(trace):return False
        for slot in slots:
            for sign,field in (("Y","positiveIds"),("N","negativeIds")):
                ids=sorted(x["id"] for x in trace if x["key"]==slot["key"] and x["state"]==sign)
                if ids!=sorted(slot[field]):return False
        pairs.append(sorted(trace,key=lambda x:x["id"]))
    return pairs[0]==pairs[1]==sorted(reference,key=lambda x:x["id"])


import json

assert all(signed(frame,refs[v]) for v,frame in matrix.items())
sample=matrix[tuple("YYYY")]
for change in ("missing","duplicate","flip","foreign","both"):
    bad=json.loads(json.dumps(sample))
    row=bad["results"][0]
    slots=row["slots"]
    if change=="missing":slots.pop()
    if change=="duplicate":slots[-1]=slots[0]
    if change=="flip":slots[0]["negativeIds"]=slots[0]["positiveIds"]
    if change=="foreign":row["source_trace"][0]["course"]="different"
    if change=="both":
        for item in bad["results"]:
            item["source_trace"][0]["course"]="different"
    assert not signed(bad,refs[tuple("YYYY")]),change
print("1024 slot pairs bound to matching traces, 5 alterations rejected")
