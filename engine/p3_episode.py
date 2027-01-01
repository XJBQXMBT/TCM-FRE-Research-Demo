"""Paired synthetic replay. Ranking functions receive only the available tickets."""
from collections import Counter
from p3_compare import lookup
from p3_map import walk_unknown,solve,digest
from v1_live import agenda,signature,admit_step,clarification
from v1_form import options
from p2_guided import literature
import json

def fixed(tickets):
    return tickets[0]

def shared(tickets):
    return max(tickets,key=lambda t:len(t["sources"]))

def episode(initial,records,rank):
    card=initial
    remaining=list(records)
    deferred=set()
    path=[]
    while True:
        frame=yield card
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
    finals={}
    extra=0
    for sid,pos,end in jobs:
        for rank in (fixed,shared):
            it=episode(cards[pos],cards[end]["records"],rank)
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
    totals=Counter()
    for sid,pos,end in jobs:
        gold=outlets(cards[end],runs[end])
        for label in ("fixed","shared"):
            reason,path,frame,rest,card=finals[sid,label]
            totals[label+" "+reason]+=1
            totals[label+" questions"]+=len(path)
            totals[label+" remaining"]+=len(rest)
            totals[label+" U"]+=sum(v=="U" for _,v in path)
            observed=outlets(card,frame) if reason in ("complete","unrecorded") else Counter()
            totals[label+" missing"]+=sum((gold-observed).values())
            totals[label+" added"]+=sum((observed-gold).values())
        a=finals[sid,"fixed"][1]
        b=finals[sid,"shared"][1]
        totals["changed"]+=a!=b
        totals["shorter"]+=len(b)<len(a)
        totals["longer"]+=len(b)>len(a)
    print("paired",len(jobs),"new frames",extra,totals,flush=True)
    assert len(finals)==256
