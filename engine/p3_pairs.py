"""Only simultaneous route evidence. No clinical equivalence or priority."""
from collections import Counter,defaultdict
from itertools import combinations
from p2_guided import literature
from v1_anchor import external
from v1_live import cat
from p2_space import digest

def matrix(jobs,cards,runs):
    identities=defaultdict(set)
    for _,_,end in jobs:
        for item in literature(cards[end],runs[end]):
            if item["role"]=="named":identities[item["route"]].add(item["item"])
    named=set(cat)-external
    assert len(named)==111 and set().union(*identities.values())==named
    assert all(len(s)==1 for s in identities.values())
    ids={route:next(iter(s)) for route,s in identities.items()}
    pairs={p:{} for p in combinations(sorted(named),2)}
    for sid,pos,end in jobs:
        for i in range(pos,end+1):
            active={}
            for row in runs[i]["results"]:
                if row["route"]=="233":continue
                item=ids[row["route"]]
                assert row.get("catalogue",item)==item and item not in active
                active[item]=row["state"]
            for a,b in combinations(sorted(active),2):
                pairs[a,b].setdefault(active[a]+active[b],(sid,i-pos))
    levels=Counter()
    for witnesses in pairs.values():
        directions=sum(s in witnesses for s in ("YN","NY"))
        levels[("both" if directions==2 else "one" if directions else "together" if witnesses else "unseen")]+=1
    print("named pairs on frozen prefixes",levels,"ledger",digest(sorted(pairs.items())))
    assert len(pairs)==6105 and len(list(combinations(sorted(cat),2)))-len(pairs)==223
    assert levels==dict(unseen=5756,together=342,one=5,both=2)
    assert digest(sorted(pairs.items()))=="be76542e1f6ebe1b3866f37f5fa00093930432bd9a3b52441e9294b569e9aa85"
    return pairs,ids


def extensions(jobs,cards,runs,tasks,outcomes):
    pairs,ids=matrix(jobs,cards,runs)
    found={}
    for k,(i,depth,ticket) in enumerate(tasks):
        original={ids[x["route"]]:x["state"] for x in runs[i]["results"] if x["route"]!="233"}
        for j,sign in enumerate("YN"):
            rows=outcomes[3*k+j]["results"]
            if any(x["state"] in ("C","X") for x in rows):continue
            active={ids[x["route"]]:x["state"] for x in rows if x["route"]!="233"}
            assert set(original)==set(active)
            for a,b in combinations(sorted(active),2):
                state=active[a]+active[b]
                if state not in ("YN","NY") or state in pairs[a,b]:continue
                assert original[a]+original[b]!=state and pairs[a,b]
                found.setdefault((a,b,state),(i,depth,ticket["key"],sign))
    gained=Counter()
    for pair,w in pairs.items():
        prior={s for s in ("YN","NY") if s in w}
        after=prior|{s for s in ("YN","NY") if (*pair,s) in found}
        if prior!=after:gained[len(prior),len(after)]+=1
    print("additional directions after one explicit answer",len(found),gained,digest(sorted(found.items())))
    for pair,example in sorted(found.items())[:3]:print("example",pair,example)
    return found
