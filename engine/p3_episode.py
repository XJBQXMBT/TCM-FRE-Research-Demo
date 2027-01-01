"""Paired synthetic replay. Ranking functions receive only the available tickets."""
from collections import Counter
from p3_compare import lookup
from p3_map import walk_unknown,solve,digest
from v1_live import e,agenda,signature,admit_step,clarification
from v1_form import options
from p2_guided import literature
import json

def fixed(tickets):
    return tickets[0]

def shared(tickets):
    return max(tickets,key=lambda t:len(t["sources"]))

def episode(initial,records,rank,history):
    card=initial
    remaining=list(records)
    deferred=set()
    path=[]
    while True:
        frame=yield card
        history.append((len(path),card,frame))
        if len(path)>400:raise AssertionError("non-termination")
        def scope(key):
            return key,tuple(sorted(signature(o) for _,group in agenda(frame)
                                    for o in group if o["next"]["key"]==key))
        tickets,stop=walk_unknown(card,frame)
        available=[t for t in tickets if scope(t["key"]) not in deferred]
        if stop=="complete":break
        if stop=="clarify" and not clarification(frame):break
        if available:
            selected=rank(available)
            k=selected["key"]
            reason,updated=lookup(card,frame,selected,remaining)
            if updated is None:
                if reason!="no_record":return "blocked_"+reason,path,frame,remaining,card
                path.append((k,"U"))
                deferred.add(scope(k))
                continue
            a=updated["records"][-1]
        else:
            # Preserve structured input order; do not search later records for a rescue.
            choices=[k for k in options(frame) if scope(k) not in deferred]
            if not choices:
                stop="unrecorded"
                break
            if not remaining:
                path.extend((k,"U") for k in choices)
                stop="clarify" if stop=="clarify" else "unrecorded"
                break
            a=remaining[0]
            k=a["key"]
            if k not in choices:return "blocked_order",path,frame,remaining,card
            try:updated=admit_step(card,frame,json.dumps(a))
            except ValueError:return "blocked_form",path,frame,remaining,card
        assert digest(updated["records"])==digest(card["records"]+[a])
        path.append((k,a["id"]))
        remaining.remove(a)
        card=updated
    return stop,path,frame,remaining,card

def experiment(jobs,cards,runs):
    cache={digest(c):r for c,r in zip(cards,runs,strict=True)}
    tasks={}
    histories={}
    finals={}
    extra=0
    for sid,pos,end in jobs:
        for rank in (fixed,shared):
            it=episode(cards[pos],cards[end]["records"],rank,histories.setdefault((sid,rank.__name__),[]))
            tasks[sid,rank.__name__]=(it,next(it))
    while tasks:
        missing={digest(c):c for it,c in tasks.values() if digest(c) not in cache}
        if missing:
            extra+=len(missing)
            cache.update(zip(missing,solve(list(missing.values())),strict=True))
        for key,(it,card) in list(tasks.items()):
            try:tasks[key]=(it,it.send(cache[digest(card)]))
            except StopIteration as done:
                finals[key]=done.value
                del tasks[key]
    def outlets(card,frame):
        return Counter(digest(x) for x in literature(card,frame))
    def states(frame):
        return Counter(digest([x["route"],e.source_locator(x["source"]),x["state"],x.get("candidate"),
                               x.get("documentary_outlet"),x.get("next")]) for x in frame["results"])
    totals=Counter()
    timing=Counter()
    for sid,pos,end in jobs:
        gold=outlets(cards[end],runs[end])
        assert gold
        times=[]
        for label in ("fixed","shared"):
            reason,path,frame,rest,card=finals[sid,label]
            assert not rest and states(frame)==states(runs[end])
            assert Counter(map(digest,card["records"]))==Counter(map(digest,cards[end]["records"]))
            history=histories[sid,label]
            snapshots=[(n,outlets(c,f)) for n,c,f in history]
            assert snapshots[-1][1]==gold
            timing[label+" extra intermediate frames"]+=sum(bool(o-gold) for _,o in snapshots)
            timing[label+" withdrawn"]+=sum(bool(a-b) for (_,a),(_,b) in zip(snapshots,snapshots[1:]))
            first=next(n for n,o in snapshots if o & gold)
            stable=next(n for j,(n,o) in enumerate(snapshots) if o==gold and all(t==gold for _,t in snapshots[j:]))
            times.append((first,stable))
            totals[label+" "+reason]+=1
            totals[label+" questions"]+=len(path)
            totals[label+" remaining"]+=len(rest)
            totals[label+" U"]+=sum(v=="U" for _,v in path)
            observed=outlets(card,frame) if reason in ("complete","unrecorded") else Counter()
            totals[label+" missing"]+=sum((gold-observed).values())
            totals[label+" added"]+=sum((observed-gold).values())
        for title,(before,after) in zip(("first","stable"),zip(*times)):
            timing[title+" "+("earlier" if after<before else "later" if after>before else "same")]+=1
            timing[title+" shared minus fixed"]+=after-before
        a=finals[sid,"fixed"][1]
        b=finals[sid,"shared"][1]
        if times[0]!=times[1]:
            print("delay witness",sid,times,flush=True)
            for label,seq in [("fixed",a),("shared",b)]:
                print(label,[(key,"unrecorded" if rid=="U" else "recorded") for key,rid in seq],flush=True)
            assert [x for x in a if x[1]!="U"]==[x for x in b if x[1]!="U"]
            assert times[1]==tuple(n+1 for n in times[0])
            # Removing just one unanswered prompt restores the original first-output prefix.
            prefix=a[:times[0][0]]
            delayed=b[:times[1][0]]
            drops=[j for j,(_,rid) in enumerate(delayed)
                   if rid=="U" and delayed[:j]+delayed[j+1:]==prefix]
            assert len(drops)==1
            print("single extra unknown",delayed[drops[0]][0],"position",drops[0]+1)
        totals["changed"]+=a!=b
        totals["shorter"]+=len(b)<len(a)
        totals["longer"]+=len(b)>len(a)
    print("paired",len(jobs),"new frames",extra,totals,flush=True)
    print("offline raw literary position, not published early",timing,flush=True)
    assert len(finals)==256 and totals["changed"]==4
    for label in ("fixed","shared"):
        assert totals[label+" complete"]==74 and totals[label+" unrecorded"]==54
        assert totals[label+" questions"]==946 and totals[label+" U"]==138
        assert totals[label+" added"]==totals[label+" missing"]==0
    assert totals["shorter"]==totals["longer"]==0

    assert timing["first same"]==timing["stable same"]==127
    assert timing["first later"]==timing["stable later"]==1
    for label in ("fixed","shared"):
        assert not timing[label+" extra intermediate frames"] and not timing[label+" withdrawn"]
    from v1_live import declared_positives
    from v1_receipt import rules,issue,verify
    work=[]
    for sid,_,end in jobs:
        assert finals[sid,"fixed"][0]==finals[sid,"shared"][0]
        for label in ("fixed","shared"):
            _,_,frame,_,card=finals[sid,label]
            for row in declared_positives(frame):
                rule=rules[row["catalogue"]]
                packet,trace=e.declared(rule,card)
                work.append((sid,label,rule,packet,trace,row))
    receipts={label:Counter() for label in ("fixed","shared")}
    consumed=Counter()
    assert work
    for (sid,label,rule,packet,trace,row),cert in zip(work,issue([w[3] for w in work]),strict=True):
        fresh=verify(rule,packet,trace,row,cert)
        records=finals[sid,label][-1]["records"]
        by_id={r["id"]:r for r in records}
        assert len(by_id)==len(records)
        used=[]
        for slot in fresh["slots"]:
            for field,sign in (("positiveIds","Y"),("negativeIds","N")):
                for rid in slot[field]:
                    r=by_id[rid]
                    assert (r["key"],r["state"])==(slot["key"],sign)
                    used.append(rid)
        assert used and Counter(used)==Counter(r["id"] for r in fresh["source_trace"])
        assert all(by_id[r["id"]]==r for r in fresh["source_trace"])
        consumed[label]+=len(used)
        if label=="fixed":
            print("slot IDs",sid,row["route"],used)
        receipts[label][sid,row["route"],digest([fresh,cert])]+=1
    print("declared receipt counts",[(k,sum(v.values())) for k,v in receipts.items()],flush=True)
    assert receipts["fixed"]==receipts["shared"]
    print("consumed slot links",consumed)
    print("identical verified declared receipts",digest(sorted(receipts["fixed"].items())))
