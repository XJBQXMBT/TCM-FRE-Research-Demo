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
    probes=defaultdict(dict)
    impact=defaultdict(dict)
    for i,run in enumerate(runs):
        states={ids[x["route"]]:x["state"] for x in run["results"] if x["route"]!="233"}
        for a,b in combinations(sorted(states),2):
            probes[a,b].setdefault(states[a]+states[b],(i,None,None,None))
    by_question=defaultdict(dict)
    frames=defaultdict(lambda:defaultdict(dict))
    for i,run in enumerate(runs):
        active={ids[x["route"]]:x["state"] for x in run["results"] if x["route"]!="233"}
        for a,b in combinations(sorted(active),2):
            state=active[a]+active[b]
            if state in ("YN","NY"):frames[a,b][i][state]="observed"
    import sys,json
    query=sys.argv[3:] if sys.argv[2:3]==["--pair"] else []
    if query and (len(query)!=2 or tuple(sorted(query)) not in pairs):
        raise ValueError("requires two distinct named catalogue IDs")
    for k,(i,depth,ticket) in enumerate(tasks):
        original={ids[x["route"]]:x["state"] for x in runs[i]["results"] if x["route"]!="233"}
        touched={ids[r] for r,_,_ in ticket["sources"] if r in ids}
        for j,sign in enumerate("YN"):
            rows=outcomes[3*k+j]["results"]
            if any(x["state"] in ("C","X") for x in rows):continue
            active={ids[x["route"]]:x["state"] for x in rows if x["route"]!="233"}
            assert set(original)==set(active)
            for a,b in combinations(sorted(active),2):
                state=active[a]+active[b]
                before=original[a]+original[b]
                relevant=touched.intersection((a,b))
                if relevant or state!=before:
                    tag=("changed" if relevant else "indirect") if state!=before else "stable"
                    impact[a,b].setdefault(tag,(i,depth,ticket["key"],sign,before,state))
                probes[a,b].setdefault(state,(i,depth,ticket["key"],sign))
                if state not in ("YN","NY"):continue
                by_question[a,b,i,depth,ticket["key"]][sign]=state
                frames[a,b][i].setdefault(state,(depth,ticket["key"],sign))
                if state in pairs[a,b]:continue
                assert original[a]+original[b]!=state and pairs[a,b]
                found.setdefault((a,b,state),(i,depth,ticket["key"],sign))
    gained=Counter()
    for pair,w in pairs.items():
        prior={s for s in ("YN","NY") if s in w}
        after=prior|{s for s in ("YN","NY") if (*pair,s) in found}
        if prior!=after:gained[len(prior),len(after)]+=1
    print("additional directions after one explicit answer",len(found),gained,digest(sorted(found.items())))
    for pair,example in sorted(found.items())[:3]:print("example",pair,example)
    assert gained=={(0,1):56,(0,2):3}
    assert digest(sorted(found.items()))=="bf4c77bc6aadfae9c38148871357511abb0c68d8b2a429f1ce527a7965fb2862"
    direct=defaultdict(list)
    for (a,b,i,d,k),states in by_question.items():
        if set(states.values())=={"YN","NY"}:
            before={ids[r["route"]]:r["state"] for r in runs[i]["results"] if r["route"]!="233"}
            direct[a,b].append((i,d,k,before[a]+before[b],states))
    print("same prefix and question, opposite full outcomes",sorted(direct))
    locations={i:(sid,i-pos) for sid,pos,end in jobs for i in range(pos,end+1)}
    def describe(pair):
        a,b=pair
        witnesses=pairs[pair]
        extra={}
        for state in ("NY","YN"):
            if (a,b,state) not in found:continue
            i,depth,key,sign=found[a,b,state]
            refs={ids[r["route"]]:r["route"] for r in runs[i]["results"] if r["route"]!="233"}
            extra[state]=dict(prefix=locations[i],unknown_before=depth,key=key,answer=sign,
                              routes=[refs[a],refs[b]])
        return dict(order=[a,b],observed=witnesses,additional=extra,
                    same_question=[(locations[i],d,k,pre,states) for i,d,k,pre,states in direct.get(pair,[])],
                    shared_prefix=[(locations[i],states) for i,states in frames.get(pair,{}).items() if len(states)==2])
    gaps=Counter()
    effects=Counter()
    levels=Counter()
    for pair in sorted(pairs):
        record=describe(pair)
        n=len(set(record["observed"])&{"YN","NY"})+len(record["additional"])
        level=("no_joint" if not record["observed"] else ("open","one","two")[n])
        levels[level]+=1
        if level=="open":
            seen=probes[pair]
            assert not ({"YN","NY"} & seen.keys())
            gap=next((label for group,label in [
                (("YY",),"joint_yes"),(("YU","UY"),"yes_pending"),
                (("UN","NU"),"pending_closed"),(("UU",),"both_pending"),
                (("NN",),"both_closed")] if any(x in seen for x in group)),"other")
            gaps[gap]+=1
            evidence=impact.get(pair,{})
            tag=next((t for t in ("indirect","changed","stable") if t in evidence),"no_probe")
            effects[tag]+=1
            record["impact"]={t:(locations[i],d,k,s,x,y) for t,(i,d,k,s,x,y) in evidence.items()}
            if gap=="joint_yes":print("joint yes",pair,record["impact"],seen["YY"])
            record["gap"]=gap
            record["examples"]={state:(locations[i],depth,key,sign) for state,(i,depth,key,sign) in seen.items()}
        if n==2:print("dual",pair,record["same_question"][:1],record["shared_prefix"][:1],list(record["additional"]))
        if query and pair==tuple(sorted(query)):
            print("PAIR",json.dumps(dict(record,level=level),sort_keys=True))
    assert levels==dict(no_joint=5756,open=283,one=61,two=5)
    assert sum(effects.values())==sum(gaps.values())==283
    print("one-answer effects",effects)
    print("post-probe levels",levels,"open by strongest observed states",gaps)
    return found
