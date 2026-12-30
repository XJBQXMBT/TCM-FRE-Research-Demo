"""Use only current Y/N/U/C, with selection independent of outlet and stored order."""
from v1_cohort import INDICES,items,sessions,DIGEST
from v1_live import start_args,select_current,agenda,signature,reply,e,rs,cat,shutil,json
from collections import Counter
from v1_anchor import inspect
import hashlib
jobs=[]
for i in INDICES:
    sid,s=sessions[i]
    f=s["initial"]["frame"]
    card=start_args(["--frame",str(f["at"]),str(f["cutoff"]),*s["initial"]["seed"]])
    bank={}
    for a in s["answers"]:
        if not a or a["ref"] is not None or a["visible"]>f["cutoff"]:continue
        if any(a[k]!=f[k] for k in ("case","course","assessment","at")):continue
        bank.setdefault(a["key"],[]).append(a)
    jobs.append(dict(card=card,bank=bank,sid=sid,seen=set()))
prev=e.old15()
temp=e.temporal_registrations()
active=jobs[:]
cost=Counter()
while active:
    print("active",len(active),flush=True)
    runs=e.batch([j["card"] for j in active],rs,cat,shutil.which("lean"),True,True,prev,temp)
    nxt=[]
    for j,f in zip(active,runs,strict=True):
        j["end"]=f
        if any(r["state"] in ("C","X") for r in f["results"]):
            j["stop"]="pause"
            continue
        pending=agenda(f)
        while True:
            cur,_=select_current(j["card"],pending,j["seen"])
            if not cur:
                j["stop"]="pending" if pending else "done"
                break
            q=cur["next"]
            j["seen"].add(signature(cur))
            signs={a["state"] for a in j["bank"].get(q["key"],[]) if e.equiv(a["value"],q["value"])}
            sign="C" if len(signs)>1 else next(iter(signs),"U")
            cost[sign]+=1
            if sign=="U":continue
            j["card"]=reply(j["card"],cur,sign)
            nxt.append(j)
            break
    active=nxt
# Only now consult selected outlet identities.
print("cost",cost,"stops",Counter(j["stop"] for j in jobs))
rows=[]
for j in jobs:
    for r in j["end"]["results"]:
        name=r.get("candidate") or r.get("documentary_outlet")
        if not name:continue
        key=items[name]["id"]
        src=r["source"]
        loc=src if isinstance(src,str) else str(src.get("clause") or src.get("location"))
        session=dict(initial=j["card"],frames=[j["end"]])
        role=inspect({key:items[name]},key,session,str(r["route"]),loc)
        assert role in ("named","external"),(j["sid"],role)
        rows.append([key,j["sid"],str(r["route"]),role])
print("short rows",len(rows),"sessions",len({r[1] for r in rows}),"IDs",len({r[0] for r in rows}))
print("IDs",sorted({r[0] for r in rows}))
print(hashlib.sha256(json.dumps(sorted(rows)).encode()).hexdigest())

# Independent expected outlet digest from historical bulk rows in V1_ADMISSION.csv.
assert len(rows)==46 and len({r[0] for r in rows})==43
assert hashlib.sha256(json.dumps(sorted(rows)).encode()).hexdigest()=="69e82171c9e077134d16f713cd1eeb8f95157b2b87875072085b30290efa85e5"
print("sessions with outlet still pending",sum(j["stop"]=="pending" and any(r[1]==j["sid"] for r in rows) for j in jobs))
