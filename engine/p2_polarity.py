"""Common observation, distinct rule polarity. Synthetic replay only."""
from v1_live import start,reply,rs,e,cat,shutil

keys=["taiyang_context","observed_neck_back_stiffness","actual_sweat","actual_wind_aversion"]
rules=[next(r for r in rs if r["id"]==rid) for rid in ("xu113-017-r14_1","xu113-026-r31_1")]
for idx,r in enumerate(rules):
    assert r["guard"]==["atom:"+keys[0],"atom:"+keys[1],"and","atom:"+keys[2]]+["not"]*idx+["and","atom:"+keys[3],"and"]
    assert all(slot["value"] is None for slot in r["slots"])
cards=[]
labels=[]
for k in keys:
    for state in "YNUC":
        for sweat in (("Y",) if k=="actual_sweat" else ("Y","N")):
            card=start(["项背强"])
            for key in keys:
                sign=state if key==k else sweat if key=="actual_sweat" else "Y"
                q=dict(key=key,phase="CURRENT",assessment=card["frame"]["assessment"],value=None)
                card=reply(card,dict(route="bulk-"+rules[0]["id"],state="U",next=q),sign)
            for r in rules:
                packet,bound=e.declared(r,card)
                assert list(bound.values())==card["records"]
            labels.append((k,state,sweat))
            cards.append(card)
frames=e.batch(cards,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
for (k,state,sweat),frame in zip(labels,frames,strict=True):
    got={r["route"]:r["state"] for r in frame["results"]}
    actual=[got["bulk-"+r["id"]] for r in rules]
    if k=="actual_sweat":
        expected=dict(Y=["Y","N"],N=["N","Y"],U=["U","U"],C=["C","C"])[state]
    else:
        expected=[state,"N"] if sweat=="Y" else ["N",state]
        if state=="C":expected=["C","C"]
    assert actual==expected,(k,state,sweat,actual,expected)
print(len(frames),"dual projections, opposite polarity preserved")
