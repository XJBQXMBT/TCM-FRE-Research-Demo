"""Auxiliary observations must not stand in for the source condition."""
from v1_live import e,rs,cat,shutil
from v1_cohort import sessions
cards=[]
labels=[]
for idx,slot,aux in [(424,"same_dose_full_limb_cold_resolved",["same_dose_feet_warm","same_dose_hands_still_cold"]),
                     (441,"same_assessment_flexible_spasm_appearance",["same_assessment_neck_stiffness"])]:
    case=sessions[idx][1]
    records=[a for a in case["answers"] if a]
    assert records[-1]["key"]==slot
    def add(label,recs):
        labels.append((idx,label))
        cards.append(dict(case["initial"],records=records[:-1]+recs))
    a=records[-1]
    add("full",[a])
    add("omit",[])
    for k in aux:
        add(k,[dict(a,key=k,state="Y")])
    if idx==424:
        add("other dose hands",[dict(a,key=aux[1],state="Y",ref="other-dose")])
        add("other dose",[dict(a,ref="other-dose")])
        add("feet and hands",[dict(a,key=k,id="aux"+str(i),state="Y") for i,k in enumerate(aux)])
    else:add("earlier",[dict(a,assessment="other-assessment")])
runs=e.batch(cards,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
for (idx,label),frame in zip(labels,runs,strict=True):
    print(idx,label,[(r["route"],r["state"]) for r in frame["results"]])

expected=["Y","U","U","N","U","U","N","Y","U","U","U"]
for (idx,label),frame,want in zip(labels,runs,expected,strict=True):
    key="r29_4" if idx==424 else "131"
    row,=[r for r in frame["results"] if r["route"]==key]
    assert row["state"]==want and bool(row.get("candidate"))==(want=="Y"),label
    if idx==424:
        assert next(r for r in frame["results"] if r["route"]=="r29_2")["state"]=="Y"
print("auxiliary and scope checks",len(expected))

# Engine fixtures may contain auxiliary evidence. Only current questions are writable.
from v1_live import admit_step,json
from v1_form import options
from v1_form_test import replay
from copy import deepcopy
refused=0
for idx,aux in [(424,("same_dose_feet_warm","same_dose_hands_still_cold")),
                (441,("same_assessment_neck_stiffness",))]:
    pos=labels.index((idx,"omit"))
    card=cards[pos]
    frame=runs[pos]
    saved=deepcopy(card)
    actual=cards[labels.index((idx,"full"))]["records"][-1]
    assert actual["key"] in options(frame)
    assert replay(card,frame,actual)==cards[labels.index((idx,"full"))]
    for key in aux:
        assert key not in options(frame)
        for state in ("Y","N"):
            try:admit_step(card,frame,json.dumps(dict(actual,key=key,state=state)))
            except ValueError:refused+=1
            else:raise AssertionError("unoffered auxiliary accepted")
            assert card==saved
assert refused==6
print("two offered records replayed; six unoffered auxiliary replacements refused")
