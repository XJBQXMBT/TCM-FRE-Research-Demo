"""Replay both modalities using the frozen engine and real receipt path."""
from v1_live import start,e,rs,cat,shutil,positive_receipts
from v1_joint import joint,prepare
from v1_readout import joint_summary
from trace_console import render,ending
prior,t=e.old15(),e.temporal_registrations()
def run(cards):
    return e.batch(cards,rs,cat,shutil.which("lean"),True,True,prior,t)
card=start(["腹中急痛","头痛","呕吐"])
frame,=run([card])
items=joint(card,frame,prior,t)
jobs,cases=prepare(card,frame)
for suffix,expected in [("r100_4","文献许可（可与）"),("r13_1","文献指向")]:
    item,=[x for x in items if x["route"].endswith(suffix)]
    lines=joint_summary([item])
    assert expected in lines[-1] and item["candidate"] in lines[-1]
    idx=next(i for row,_,i in jobs if row["route"]==item["route"])
    full,=run([cases[idx]])
    receipt,=[x for x in positive_receipts(cases[idx],full) if x["route"]==item["route"]]
    assert receipt["certificate"]==item["hypothetical_receipt"]
    assert receipt["role"]==item["role"]
    for view in (render,ending):
        line=next(x for x in view(full) if x.startswith(item["route"]+" "))
        assert expected in line
    if suffix=="r100_4":
        from v1_live import preview
        before=dict(cases[idx],records=cases[idx]["records"][:-1])
        pending,=run([before])
        current,=[r for r in pending["results"] if r["route"]==item["route"]]
        last=cases[idx]["records"][-1]
        assert current["next"]["key"]==last["key"] and last["state"]=="Y"
        views=preview(before,pending,current,prior,t)
        outlet=views["Y"]["声明式假设出口"][item["route"]]
        assert outlet==dict(模态=expected,方名=item["candidate"],出处=item["source"],
                            截止=before["frame"]["cutoff"])
        assert item["route"] not in views["N"]["声明式假设出口"]
        print("preview Y/N OK",flush=True)
    print(suffix,expected,"OK",flush=True)
limits=[x["value"] for i in items for x in i["changes"] if x["value"] is not None]
assert limits and all("证据限定 "+v in "\n".join(joint_summary(items)) for v in limits)
print("qualified",len(limits))
