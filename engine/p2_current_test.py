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
