"""All later simple questions reached by leaving earlier prompts unanswered."""
from collections import Counter
from p3_map import walk_unknown,respond,solve,digest,e

def check(cards,runs,jobs):
    tasks=[]
    variants=[]
    for i,(card,frame) in enumerate(zip(cards,runs,strict=True)):
        tickets,_=walk_unknown(card,frame)
        seen=set()
        for j,ticket in enumerate(tickets):
            tasks.append((i,j,ticket))
            for sign in "YNC":
                updated,_,_=respond(card,frame,seen,dict(token=ticket["token"],answer=sign))
                fresh=updated["records"][len(card["records"]):]
                assert all(x["key"]==ticket["key"] for x in fresh)
                assert "".join(x["state"] for x in fresh)==("YN" if sign=="C" else sign)
                variants.append(updated)
            _,seen,_=respond(card,frame,seen,dict(token=ticket["token"],answer="U"))
    assert len({i for i,j,_ in tasks if j})==104 and sum(j>0 for i,j,_ in tasks)==241
    assert len(tasks)==569 and len({i for i,_,_ in tasks})==328
    print("328 eligible prefixes, 328 first and 241 later questions, solving",len(variants),flush=True)
    outcomes=solve(variants)
    assert len(outcomes)==3*len(tasks)
    evidence=Counter()
    first=Counter()
    later=Counter()
    distinct=set()
    split=Counter()
    ledger=[]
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
        group=tuple(sorted(choices))
        evidence[group]+=1
        (later if j else first)[group]+=1
        owners=sorted((source[0],state) for source,state in zip(ticket["sources"],choices,strict=True))
        ledger.append((i,j,ticket["key"],owners))
        if any(x[0]=="N" and x[1] in "YU" for x in choices) and any(
                x[1]=="N" and x[0] in "YU" for x in choices):
            split[ticket["key"]]+=1
        if len(set(choices))>1:
            route_pairs.add(tuple(sorted(t[0] for t in ticket["sources"])))
    print("first",first,"opposite closures",split,"ledger",digest(ledger))
    assert later=={("UNC",):182,("UNC","UNC"):54,("YNC",):5}
    print("owner states Y/N/C",evidence,"key-route count",len(distinct),"different signatures",len(route_pairs))
    assert all(x.endswith("C") for group in evidence for x in group)
    same=[x for x in ledger if all(v[0]==v[1] for _,v in x[3])]
    print("no yes/no separation",same)
    assert len(same)==1 and same[0][1]==0 and same[0][3][0][1]=="YYC"
    assert split=={"thirst_observed_73":4,"actual_sweat":2}
    assert digest(ledger)=="edb2c8e63d6ac086b301c1d8a27753e4e95ecd76b3d55838600d2388594c9cc4"

    from p3_map import effect
    roles=Counter(effect([v[:2] for _,v in owners]) for _,_,_,owners in ledger)
    print("owner effects",roles)
    assert roles==dict(single=448,joint=114,opposite=6,known_only=1)

    # Input is restricted to the current question and its simulated owner states.
    # Never look at stored responses, final outputs or future frames to rank.
    groups={}
    for i,j,key,owners in ledger:
        groups.setdefault(i,[]).append((j,key,tuple(s[:2] for _,s in owners)))
    def prefer(rows):
        return sorted(rows,key=lambda row:effect(row[2])!="opposite")
    def joint(rows):
        return sorted(rows,key=lambda row:-len(row[2]))
    test=[(0,"a",("UN",)),(1,"b",("UN","UN")),(2,"c",("UN","NU"))]
    assert prefer(test)==[test[2],test[0],test[1]]
    assert joint(test)==[test[1],test[2],test[0]]
    changes=Counter()
    for rows in groups.values():
        assert [r[0] for r in rows]==list(range(len(rows)))
        ordered=prefer(rows)
        wide=joint(rows)
        assert sorted(ordered)==sorted(wide)==rows
        changes["opposite first"]+=effect(rows[0][2])=="opposite"
        changes["alternative exists"]+=len(rows)>1
        changes["opposite reorder"]+=ordered!=rows
        changes["joint reorder"]+=wide!=rows
        changes["joint new first"]+=wide[0]!=rows[0]
    assert changes["opposite first"]==6 and changes["opposite reorder"]==0
    assert changes["alternative exists"]==104
    print("isolated question order, fresh prefixes only",changes)

    from p3_map import collateral,affected_effect
    counts=Counter()
    contrasts=Counter()
    full_order={}
    for k,(i,_,ticket) in enumerate(tasks):
        changes={}
        for j,sign in enumerate("YNC"):
            result=outcomes[3*k+j]
            extra=collateral(runs[i],result,ticket)
            before={r["route"]:r["state"] for r in runs[i]["results"]}
            after={r["route"]:r["state"] for r in result["results"]}
            owners={r for r,_,_ in ticket["sources"]}
            changes[sign]=dict(owners=[(r,after[r]) for r in owners],other_changes=extra,
                               clarify=any(s in ("C","X") for s in after.values()))
            assert {r for r,_,_,_ in extra}=={r for r in before if before[r]!=after[r]}-owners
            for r,loc,x,y in extra:
                assert (x,y)==(before[r],after[r])
                counts[sign,x,y]+=1
                if sign=="Y" or x=="N":
                    sid,pos,end=next(job for job in jobs if job[1]<=i<=job[2])
                    print("exceptional change",sid,i-pos,ticket["key"],sorted(owners),sign,r,loc,x,y)
        y,n=({r["route"]:r["state"] for r in f["results"]} for f in outcomes[3*k:3*k+2])
        affected=owners|{r for r in before if before[r]!=y[r] or before[r]!=n[r]}
        expected=effect([y[r]+n[r] for r in affected])
        if any(changes[s]["clarify"] for s in "YN"):expected="clarify"
        assert affected_effect(changes)==expected
        primary=effect([y[r]+n[r] for r in owners])
        if primary!=expected:contrasts[primary,expected]+=1
        full_order.setdefault(i,[]).append((ticket["key"],expected))
    assert len(full_order)==328
    reordered=0
    for i,sequence in full_order.items():
        ranked=sorted(sequence,key=lambda q:q[1]!="opposite")
        reordered+=ranked!=sequence
        for rank,(key,role) in enumerate(sequence):
            if role=="opposite":
                sid,pos,_=next(job for job in jobs if job[1]<=i<=job[2])
                print("opposite location",sid,i-pos,key,rank,len(sequence))
    print("affected opposite reorders",reordered)
    print("including other affected routes",contrasts)
    assert counts=={("C","U","C"):107,("N","U","N"):106,("C","N","C"):3,("Y","U","N"):1}
    print("non-owner changes",counts)
    from p3_pairs import extensions
    extensions(jobs,cards,runs,tasks,outcomes)
