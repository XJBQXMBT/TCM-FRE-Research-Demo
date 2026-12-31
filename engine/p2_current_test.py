from p2_protocol import *
def ask(q):
 print(q["question"],flush=True)
 return dict(token=q["token"],answer="有")
r=session(["热多寒少"],ask)
print(r["stop"],[(a["ticket"]["key"],len(a["ticket"]["sources"])) for a in r["audit"]])
assert len(r["audit"])==5
assert [a["ticket"]["key"] for a in r["audit"]]==["taiyang_context","actual_fever","actual_cold_aversion","more_heat_than_cold","observed_pulse_micro_weak"]
assert len(r["audit"][0]["ticket"]["sources"])==2
assert all(obs["ref"] is None for a in r["audit"] for obs in a["records"])
assert r["stop"].startswith("需结构化事件")

# Synthetic falsifiers. The two projection guards must reject before adapter lookup.
from p2_current import unique_record,projected,declared_projection
obs=dict(id="synthetic",course="one",state="Y")
assert unique_record(dict(records=[obs]),dict(obs))
for records in ([],[dict(obs,course="two")],[obs,obs],[obs,dict(obs,state="N")],
                [dict(obs,state="N"),obs]):
    card=dict(records=records)
    assert not declared_projection(card,"unused",obs)
    assert not projected(card,"unused",obs,{})
print("5 invalid identity cases rejected on both sides")

from p2_source import Source,Observation
def propose(payload):
    assert set(payload)=={"token","text","question"}
    assert payload["text"]=="未记" and payload["question"]==r["audit"][0]["ticket"]["question"]
    return dict(token=payload["token"],state="U",span=[0,2])
obs=Observation(Source("fixture","v1","未记"),"synthetic-live","course-one","now",100,100)
channel=(obs,"stub",propose)
try:session(["热多寒少"],ask,proposal_only=channel)
except ValueError:pass
else:raise AssertionError("mixed channels")
pending=session(["热多寒少"],None,proposal_only=channel)
assert pending["stop"]=="pending" and pending["audit"]==pending["receipts"]==[]
assert pending["proposal"]["condition"]=="taiyang_context"
assert pending["proposal"]["review"]=="pending" and pending["proposal"]["state"]=="U"
assert pending["proposal"]["span"] is not pending["archived"]["span"]
print("session proposal replayed; no fact, route choice or receipt")

def prefix_of(audit):
    return tuple(dict(token=step["ticket"]["token"],answer=step["answer"]) for step in audit)
def second(payload):
    assert set(payload)=={"token","text","question"}
    assert payload["question"]==r["audit"][1]["ticket"]["question"]
    return dict(token=payload["token"],state="U",span=[0,2])
prefix=prefix_of(r["audit"][:1])
def resume(pr,gen):
    return session(["热多寒少"],None,proposal_only=(obs,"stub",gen),trusted_prefix=pr)
later=resume(prefix,second)
assert later["stop"]=="pending" and later["audit"]==r["audit"][:1]
assert later["proposal"]["condition"]=="actual_fever" and not later["receipts"]
def never(_):raise AssertionError("stale turn reached generator")
for bad in ((pending["proposal"],),(pending["archived"],),prefix_of(r["audit"][1:2])):
    try:resume(bad,never)
    except ValueError:continue
    raise AssertionError("untrusted prefix")
try:resume(prefix,lambda _:pending["archived"])
except ValueError:pass
else:raise AssertionError("stale proposal")
print("second turn bound, 4 invalid replays rejected")

# A different daily episode cannot be justified by structurally identical fields.
from copy import deepcopy
from p2_current import checked
from v1_live import agenda
card=start(["热多寒少"])
frame,=e.batch([card],rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
owners=[o for _,group in agenda(frame) for o in group if o["next"]["key"]=="taiyang_context"]
assert len(owners)==2 and checked(card,owners)
for field in ("selected_day_group","explicit_complete_count","attacks_as_separate_event_ids"):
    forged=deepcopy(owners)
    next(o for o in forged if not o["route"].startswith("bulk-"))["next"]["binding"][field]="other"
    assert checked(card,forged) is None
print("three substituted day bindings rejected")
