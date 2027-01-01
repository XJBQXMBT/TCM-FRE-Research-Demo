"""Read the frozen answer bank only after ranking; no implicit time substitution."""
from collections import Counter
import json
from v1_live import admit_step
from p3_questions import walk_unknown
from p2_space import digest

def plan(card,frame):
    tickets,_=walk_unknown(card,frame)
    if len(tickets)<2:return None
    wide=max(tickets,key=lambda t:len(t["sources"]))
    if wide==tickets[0]:return None
    return tickets[0],wide

def lookup(card,frame,question,remaining):
    matches=[a for a in remaining if a["key"]==question["key"]]
    if not matches:return "no_record",None
    if len(matches)!=1:return "multiple",None
    a,=matches
    f=card["frame"]
    if (a["assessment"],a["at"])!=(f["assessment"],f["at"]) or a["ref"] is not None:
        return "scope",None
    try:updated=admit_step(card,frame,json.dumps(a))
    except ValueError:return "guard",None
    assert digest(updated["records"])==digest(card["records"]+[a])
    return "available",updated

def check(jobs,cards,runs):
    plans={i:p for i,(c,f) in enumerate(zip(cards,runs,strict=True)) if (p:=plan(c,f))}
    assert len(plans)==28
    stats=Counter()
    changed_sessions=set()
    simultaneous=Counter()
    for sid,pos,end in jobs:
        for i in range(pos,end+1):
            if i not in plans:continue
            changed_sessions.add(sid)
            remaining=cards[end]["records"][i-pos:]
            pair=[]
            from v1_live import agenda
            pending={r["next"]["key"] for _,group in agenda(runs[i]) for r in group}
            first,other=plans[i]
            assert first["key"]!=other["key"] and {first["key"],other["key"]}<=pending
            accepted=[]
            for t in plans[i]:
                reason,updated=lookup(cards[i],runs[i],t,remaining)
                pair.append(reason)
                if updated:
                    a=updated["records"][-1]
                    accepted.append((t["key"],a["id"]))
                    for change in (dict(course="foreign"),dict(assessment="foreign"),
                                   dict(visible=cards[i]["frame"]["cutoff"]+1)):
                        assert not lookup(cards[i],runs[i],t,[dict(a,**change)])[1]
                    assert lookup(cards[i],runs[i],t,[a,a])[0]=="multiple"
            stats[tuple(pair)]+=1
            if len(accepted)==2:
                assert accepted[0][1]!=accepted[1][1]
                simultaneous[sid]+=1
                print("paired input IDs",sid,i-pos,accepted)
    print("both recorded and admitted from identical state",simultaneous,
          "default token alternatives still require deferral")
    print("changed first, sessions",len(changed_sessions),"fixed vs shared availability",stats)
    assert sum(stats.values())==28
