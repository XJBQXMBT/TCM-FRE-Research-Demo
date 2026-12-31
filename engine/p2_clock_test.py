"""Trusted clock and timestamp preservation, without a target in the input."""
from p2_guided import guided
from p2_protocol import session
from v1_cohort import INDICES,sessions
from v1_live import start_args

clocks=set()
for idx in INDICES:
    c=sessions[idx][1]["initial"]
    f=c["frame"]
    a,b=f["at"],f["cutoff"]
    clone=start_args(["--frame",str(a),str(b),*c["seed"]])
    assert a<=b and clone["frame"]["at"]==a and clone["frame"]["cutoff"]==b
    clocks.add((a,b))
print("initial clocks",len(clocks),"sessions",len(INDICES))
def trial(visible):
    stream=iter(["/form","1","Y","operator-one","@","3157",str(visible),"","","OK","/"])
    return guided(["项背强"],lambda _:next(stream),lambda *_:None,clock=(3157,3184))
ok=trial(3184)
r,=ok["audit"][0]["records"]
assert (r["id"],r["at"],r["visible"])==("operator-one",3157,3184)
late=trial(3185)
assert not late["audit"] and not late["receipts"] and late["stop"]=="not_submitted"
try:session(["项背强"],None,proposal_only=(None,None,None),clock=(3157,3184))
except ValueError as err:assert str(err)=="operator clock only"
else:raise AssertionError("model selected a clock")
print("guided clock boundary and model isolation passed")
