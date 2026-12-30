"""Route-local agenda from frozen session rows. Never merge different owner states."""
from plan_data import *
def agenda(frame):
    pending=[r for r in frame["results"] if r.get("next")]
    result=[]
    for q in e.questions(frame):
        rows=[]
        for owner in q["affects_routes"]:
            candidates=[r for r in pending if r["route"]==owner["route"] and r["next"]["key"]==q["key"]
                        and e.source_locator(r["source"])==owner["source"] and r["next"].get("witness")==owner["span"]]
            if len(candidates)!=1:raise ValueError("ambiguous owner")
            r=candidates[0]
            pending.remove(r)
            rows.append(r)
        for state in sorted(set(r["state"] for r in rows)):
            selected=[r for r in rows if r["state"]==state]
            result.append((state,selected))
    if pending:raise ValueError("unassigned question")
    return result
if __name__=="__main__":
    counts=collections.Counter()
    for w in e.read(D/"release-ledger.json")["waves"]+["prior15"]:
        for j,s in enumerate(e.read(D.parent/(D.name+"-traces")/(w+".json")),1):
            for n,f in enumerate(s["frames"]):
                qs=agenda(f)
                counts["frames"]+=1
                counts["owners"]+=sum(len(v) for _,v in qs)
                counts["mixed"]+=len({st for st,v in qs})>1
                counts.update(st for st,_ in qs)
    print(counts)
    assert counts==dict(owners=6797,U=6379,frames=2845,C=5,mixed=2,X=2)
