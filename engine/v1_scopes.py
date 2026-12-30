"""M2 observed questions. Group display within one frame only; never propagate answers."""
from collections import defaultdict, Counter
import json

def signature(r):
    q=r["next"]
    # Witness offsets belong to the route and stay on each member.
    fields={k:v for k,v in q.items() if k!="witness"}
    fields["_adapter"]=r.get("research_generation","declared")
    fields["_state"]=[r["state"],r["status"]]
    if q.get("phase")!="CURRENT" or q.get("binding") or not q.get("assessment"):
        fields["_route"]=r["route"]
    return json.dumps(fields,sort_keys=True,ensure_ascii=False)

def groups(frame):
    buckets=defaultdict(list)
    for r in frame["results"]:
        if r.get("next"):
            buckets[signature(r)].append(r)
    return list(buckets.values())

if __name__=="__main__":
    from v1_inventory import sessions,view
    from agenda import agenda
    ledger=defaultdict(set)
    total=Counter()
    for stem,arr in sessions.items():
        for s in arr:
            for frame in s["frames"]:
                rows=[r for r in frame["results"] if r.get("next")]
                blocks=[block for _,owners in agenda(frame) for block in groups({"results":owners})]
                assert Counter(map(id,rows))==Counter(id(r) for b in blocks for r in b)
                total.update(raw=len(rows),display=len(blocks))
                for r in rows:
                    q=r["next"]
                    ledger[q["key"]].add(signature(r))
                    total["explicit_phase" if q.get("phase") else "keep_route"]+=1
    print(total,len(ledger),sum(len(v)>1 for v in ledger.values()))
    (view/"v1-scopes.json").write_text(json.dumps({k:sorted(v) for k,v in sorted(ledger.items())},ensure_ascii=False),encoding="utf8")
