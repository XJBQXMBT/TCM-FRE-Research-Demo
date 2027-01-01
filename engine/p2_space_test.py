from p2_space import prompt,apply
from v1_live import start,e,rs,cat,shutil
from copy import deepcopy
prior,t=e.old15(),e.temporal_registrations()
def run(cards):
    return e.batch(cards,rs,cat,shutil.which("lean"),True,True,prior,t)
c=start(["项背强"])
seen=set()
for i in range(6):
    f,=run([c])
    p,r=prompt(c,f,seen)
    print(p["key"],len(p["sources"]),flush=True)
    a=dict(token=p["token"],state="Y")
    if p["key"]=="actual_sweat":break
    c,seen,_=apply(c,f,seen,a)
assert p["key"]=="actual_sweat" and len(p["sources"])==2
assert {x[0].split("-")[-1] for x in p["sources"]}=={"r14_1","r31_1"}
out=[apply(c,f,seen,dict(a,state=s))[0] for s in "YNUC"]
assert out[2]==c
for s,frame in zip("YNUC",run(out),strict=True):
    states=[r["state"] for r in sorted(frame["results"],key=lambda x:x["route"])]
    print(s,states,flush=True)
    assert states=={"Y":["U","N"],"N":["N","U"],"U":["U","U"],"C":["C","C"]}[s]
def reject(card,frame,ans):
    try:apply(card,frame,seen,ans)
    except ValueError:return
    raise AssertionError("unexpected admission")
for k,v in dict(case="another",course="episode2",assessment="prior",at=99,cutoff=101).items():
    reject(dict(c,frame=dict(c["frame"],**{k:v})),f,a)
for k,v in dict(binding={"dose":"second"},phase="BEFORE",value="different",site="other",degree="greater").items():
    changed=deepcopy(f)
    changed["results"][0]["next"][k]=v
    reject(c,changed,a)
reject(c,f,dict(a,route="chosen"))
reject(out[0],f,a)
print("12 rejected")
for field in ("line","text","value","evidence_role","witness"):
    altered=deepcopy(f)
    if field=="line":altered["results"][0]["source"]["line"]+=1
    else:
        for row in altered["results"]:
            if field=="witness":row["next"]["witness"]["start"]+=1
            else:row["next"][field]="other"
    try:prompt(c,altered,seen)
    except ValueError:pass
    else:raise AssertionError("unbound shared question: "+field)
print("five fresh shared question substitutions rejected")
# Synthetic agenda with a dose-bound homonym and an independent observation.
mixed=deepcopy(f)
mixed["results"][0]["next"]["binding"]={"dose":"second"}
alt=deepcopy(f["results"][1])
alt["route"]="bulk-independent-fixture"
alt["next"]=dict(alt["next"],key="actual_headache",text="独立合成问题")
mixed["results"].append(alt)
ticket,_=prompt(c,mixed,seen)
assert ticket["key"]=="actual_headache"
reject(c,mixed,a)
updated,_,_=apply(c,mixed,seen,dict(token=ticket["token"],state="N"))
assert updated["records"][len(c["records"]):][0]["key"]=="actual_headache"
print("blocked homonym isolated; independent question retained")

# Reuse the actual last prompt of the same synthetic comparison.
from p2_source import Source,Observation,ask_current,review_current
from dataclasses import replace
cf=c["frame"]
o=Observation(Source("fragment","v1","未记"),cf["case"],cf["course"],cf["assessment"],cf["at"],cf["cutoff"])
req=ask_current(c,f,seen,o,"stub")
assert set(req)=={"token","question","text"}
answer=dict(token=req["token"],state="U",span=[0,2])
pending=review_current(c,f,seen,o,"stub",answer)
assert pending["review"]=="pending" and pending["condition"]=="actual_sweat"
assert pending["scope"]["visible"]==cf["cutoff"] and pending["state"]=="U"
for change in (dict(case="other"),dict(course="earlier"),dict(assessment="prior"),
               dict(at=o.at-1),dict(visible=o.visible+1),dict(event="B"),dict(dose="D"),
               dict(site="elsewhere"),dict(degree="higher")):
    try:review_current(c,f,seen,replace(o,**change),"stub",answer)
    except ValueError:continue
    raise AssertionError(change)
reject(c,f,pending)
print("pending at cutoff, 9 mismatches and direct write rejected")

from p2_source import replay_current
from copy import deepcopy
import json
for sign in "YNUC":
    bound=replace(o,site="site-A",degree="degree-A")
    packet=ask_current(c,f,seen,bound,"stub")
    archived=json.loads(json.dumps(dict(token=packet["token"],state=sign,span=[0,2])))
    shown=review_current(c,f,seen,bound,"stub",archived)
    def check(shown):
        return replay_current(c,f,seen,bound,"stub",archived,shown)
    assert check(shown)==shown and shown["review"]=="pending"
    for field,value in (("review","approved"),("state","N" if sign=="Y" else "Y"),
                        ("condition","other"),("raw","other"),("span",[False,2]),
                        ("source","other"),("sourceVersion","v2"),("sourceDigest","other"),
                        ("scope.site","B"),("scope.degree",None),("scope.course","B"),
                        ("scope.event","B"),("scope.dose","B"),("scope.visible",o.visible+1)):
        altered=deepcopy(shown)
        if "." in field:altered["scope"][field.split(".")[1]]=value
        else:altered[field]=value
        try:check(altered)
        except ValueError:continue
        raise AssertionError(field)
print("4 archived proposal replays, 56 display substitutions rejected")

# The same two characters occur before and during assessment. Never recover offsets by first match.
dual=replace(o,source=Source("fragment","v1","先前汗出，当前汗出未记"))
packet=ask_current(c,f,seen,dual,"stub")
past=dict(token=packet["token"],state="U",span=[2,4])
now=dict(past,span=[7,9])
def render_span(msg):
    return review_current(c,f,seen,dual,"stub",msg)
a,b=map(render_span,(past,now))
assert a["raw"]==b["raw"]=="汗出" and a["span"]!=b["span"]
for msg,display,other in ((past,a,b),(now,b,a)):
    assert replay_current(c,f,seen,dual,"stub",msg,display)==display
    assert display["review"]=="pending"
    for source,shown in ((dual,other),(replace(dual,source=replace(dual.source,version="v2")),display),
                         (replace(dual,source=replace(dual.source,text="先前汗出，当前汗出明确")),display)):
        try:replay_current(c,f,seen,source,"stub",msg,shown)
        except ValueError:continue
        raise AssertionError("unbound repeated text")
print("2 identical-text offsets replayed; 6 crossed displays or snapshots refused; pending only")

# Record constructor boundary only. Padding is not passed to the Lean engine.
from v1_live import reply
base=start(["项背强"])
owner=dict(route="bulk-limit-fixture",state="U",
           next=dict(key="actual_sweat",phase="CURRENT",assessment=base["frame"]["assessment"],value=None))
for size in (118,119,120):
    padded=dict(base,records=[dict(id=f"live-{i+1}") for i in range(size)])
    snapshot=deepcopy(padded)
    for sign,states in (("Y","Y"),("N","N"),("U",""),("C","YN")):
        try:result=reply(padded,owner,sign)
        except ValueError as err:
            assert str(err)=="记录上限" and (size,sign) in {(119,"C"),(120,"C"),(120,"Y"),(120,"N")}
        else:
            assert len(result["records"])<=120
            assert "".join(v["state"] for v in result["records"][size:])==states
        assert padded==snapshot
print("12 constructor limits, no partial conflict write")

# Enumerate Lean capacity decisions; compare only the append/reject contract.
from pathlib import Path
import subprocess
spec=Path(__file__).with_name("P2Capacity.lean")
lines=subprocess.check_output([shutil.which("lean"),"-DwarningAsError=true","--run",str(spec)],
                              encoding="utf8").splitlines()
expected={}
for line in lines:
    if line.startswith("'P2Capacity."):
        print(line)
        continue
    n,sign,outcome=line.split()
    assert (int(n),sign) not in expected
    expected[int(n),sign]=outcome
assert len(expected)==484
for size in range(121):
    padded=dict(base,records=[dict(id=f"live-{i+1}") for i in range(size)])
    for sign in "YNUC":
        snapshot=deepcopy(padded)
        try:updated=reply(padded,owner,sign)
        except ValueError as err:
            assert str(err)=="记录上限"
            actual="reject"
        else:
            assert updated["records"][:size]==snapshot["records"]
            actual="ok"+"".join(rec["state"] for rec in updated["records"][size:])
        assert actual==expected[size,sign] and padded==snapshot,(size,sign,actual)
print("Lean vs reply: 484/484 capacity outcomes")

import runpy
runpy.run_path(str(Path(__file__).with_name("p2_polarity.py")),run_name="__main__")

# A prior operator entry can collide with either half of an automated conflict pair.
for previous,ref,want in (("custom",None,["live-2","live-3"]),
                          ("live-2","live-3",["live-4","live-5"]),
                          ("live-3","live-4",["live-2","live-5"])):
    card=dict(base,records=[dict(id=previous,ref=ref)])
    before=deepcopy(card)
    for sign in "YNUC":
        result=reply(card,owner,sign)
        fresh=result["records"][1:]
        assert [x["id"] for x in fresh]==want[:{"Y":1,"N":1,"U":0,"C":2}[sign]]
        assert result["records"][:1]==before["records"] and card==before
print("12 record identity probes: reserved ids and references preserved")
