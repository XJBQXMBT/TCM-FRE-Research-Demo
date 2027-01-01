"""All later simple questions reached by leaving earlier prompts unanswered."""
from collections import Counter
from p3_map import walk_unknown,respond,solve,digest,e

def check(cards,runs):
    tasks=[]
    variants=[]
    for i,(card,frame) in enumerate(zip(cards,runs,strict=True)):
        tickets,_=walk_unknown(card,frame)
        if len(tickets)<2:continue
        seen=set()
        for j,ticket in enumerate(tickets):
            if j:
                tasks.append((i,j,ticket))
                for sign in "YNC":
                    updated,_,_=respond(card,frame,seen,dict(token=ticket["token"],answer=sign))
                    fresh=updated["records"][len(card["records"]):]
                    assert all(x["key"]==ticket["key"] for x in fresh)
                    assert "".join(x["state"] for x in fresh)==("YN" if sign=="C" else sign)
                    variants.append(updated)
            _,seen,_=respond(card,frame,seen,dict(token=ticket["token"],answer="U"))
    assert len(set(i for i,_,_ in tasks))==104 and len(tasks)==241
    print("104 eligible prefixes, 241 later questions, solving",len(variants),flush=True)
    outcomes=solve(variants)
    assert len(outcomes)==3*len(tasks)
    evidence=Counter()
    distinct=set()
    route_pairs=set()
    for k,(i,j,ticket) in enumerate(tasks):
        rows=outcomes[3*k:3*k+3]
        choices=[]
        for route,source,_ in ticket["sources"]:
            states=[]
            for f in rows:
                row,=[x for x in f["results"] if x["route"]==route and e.source_locator(x["source"])==source]
                states.append(row["state"])
            choices.append("".join(states))
            distinct.add((ticket["key"],route))
        evidence[tuple(sorted(choices))]+=1
        if len(set(choices))>1:
            route_pairs.add(tuple(sorted(t[0] for t in ticket["sources"])))
    print("owner states Y/N/C",evidence,"key-route count",len(distinct),"different signatures",len(route_pairs))
    assert all(x.endswith("C") for group in evidence for x in group)
    assert all(any(x[0]!=x[1] for x in group) for group in evidence)
