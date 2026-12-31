"""Check current residual collisions without granting cross-route equivalence."""
from collections import Counter,defaultdict
from v1_live import agenda,signature
from p2_current import checked
from p2_space import prompt,NeedsStructure,apply

def review(card,frame,pending):
    owners=defaultdict(list)
    for _,members in agenda(frame):
        for r in members:
            owners[r["next"]["key"]].append(r)
    blocked=Counter()
    for key,rows in owners.items():
        scopes=set(map(signature,rows))
        if len(scopes)<2:continue
        assert not checked(card,rows),key
        selected=[q for q in pending if q["key"]==key]
        assert len(selected)==len(scopes)
        routes=tuple(sorted(r["route"] for r in rows))
        assert sorted(o["route"] for q in selected for o in q["owners"])==list(routes)
        blocked[key,routes]+=1
    if blocked:
        seen=set()
        for _ in range(len(owners)+1):
            try:ticket,_=prompt(card,frame,seen)
            except NeedsStructure:break
            assert all(ticket["key"]!=k for k,_ in blocked)
            updated,seen,_=apply(card,frame,seen,dict(token=ticket["token"],state="U"))
            assert updated==card
        else:raise AssertionError("unknown loop")
    return blocked

def check(d):
    assert d=={
        ("prior_actual_purge",("xu113-004-r21_1","xu113-005-r22_1-inherits-21")):1,
        ("pre_shanghan_context",("r29_2","r29_4")):2,
        ("actual_sweating_procedure",("r76_5","r76_7","r76_8")):3,
    },d
    print("distinct-scope cases",sum(d.values()),"additional scopes",sum((len(r)-1)*n for (_,r),n in d.items()))
