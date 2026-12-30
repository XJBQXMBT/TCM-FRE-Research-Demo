"""Replay only the preselected positive cohort. No private traces or target in solver inputs."""
from v1_live import e,rs,cat,shutil,json,admit_step,start
from plan_data import D
from v1_anchor import inspect
import hashlib
INDICES=[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 64, 68, 72, 76, 80, 84, 88, 92, 96, 100, 104, 108, 112, 116, 120, 124, 128, 132, 135, 138, 141, 144, 145, 147, 150, 151, 153, 156, 159, 162, 166, 170, 174, 177, 180, 183, 187, 191, 194, 197, 198, 199, 200, 201, 202, 203, 206, 210, 214, 218, 222, 225, 229, 230, 233, 236, 239, 242, 245, 248, 251, 254, 257, 260, 263, 268, 274, 280, 285, 290, 295, 299, 303, 307, 313, 317, 320, 324, 329, 332, 335, 341, 349, 353, 357, 362, 367, 370, 373, 376, 388, 399, 401, 403, 405, 407, 409, 410, 413, 414, 418, 422, 424, 425, 426, 427, 428, 429, 434, 438, 441, 444]
DIGEST="7e265465b6d5cb56f14687c23d658c502d671dd03ec8244135008a333d98e9a4"
items={i["name"]:i for i in e.read(D/"catalogue.json")["items"]}
assert len(items)==113
sessions=[]
for wave in [*e.read(D/"release-ledger.json")["waves"],"prior15"]:
    cases=([v["input"] for v in e.read(D/"prior15/独立全15逐问矩阵.json")["sessions"]]
           if wave=="prior15" else e.read(D/"qa"/(wave+".json"))["cases"])
    sessions.extend((f"{wave}.{i}",case) for i,case in enumerate(cases,1))
assert len(sessions)==448 and len(set(INDICES))==len(INDICES)==128
cards=[]
jobs=[]
for idx in INDICES:
    sid,case=sessions[idx]
    card=case["initial"]
    start(card["seed"])
    assert not card["records"]
    pos=len(cards)
    cards.append(card)
    answers=[a for a in case["answers"] if a is not None]
    for a in answers:
        card=dict(card,records=card["records"]+[a])
        cards.append(card)
    jobs.append((sid,pos,answers))
print("recomputing",len(cards),"frames",flush=True)
runs=e.batch(cards,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
assert len(runs)==len(cards)
rows=[]
locations=[]
for sid,pos,answers in jobs:
    for i,a in enumerate(answers):
        assert admit_step(cards[pos+i],runs[pos+i],json.dumps(a))==cards[pos+i+1],(sid,i)
    end=runs[pos+len(answers)]
    session=dict(initial=cards[pos],frames=[dict(answer=a) for a in answers]+[end])
    for r in end["results"]:
        name=r.get("candidate") or r.get("documentary_outlet")
        if not name:continue
        key=items[name]["id"]
        src=r["source"]
        loc=src if isinstance(src,str) else str(src.get("clause") or src.get("location"))
        role=inspect({key:items[name]},key,session,str(r["route"]),loc)
        assert role in ("named","external"),(sid,role)
        locations.append([key,sid,str(r["route"]),loc])
        rows.append([key,sid,str(r["route"]),role])
assert hashlib.sha256(json.dumps(sorted(locations)).encode()).hexdigest()=="e959994396c5cfe5ef57bc2ac20563a7082371b782e63dfe459391350b2638f1"
assert hashlib.sha256(json.dumps(sorted(rows)).encode()).hexdigest()==DIGEST
for role,total in [("named",111),("external",2)]:
    keys={k for k,_,_,v in rows if v==role}
    assert len(keys)==total
    print(role,len(keys))
assert len(rows)==134 and len({s for _,s,_,_ in rows})==128
print("128 admitted sessions, 134 verified outlets",DIGEST)
