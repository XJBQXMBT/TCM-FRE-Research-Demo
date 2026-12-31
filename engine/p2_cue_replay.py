from p2_cues import vocabulary,start,e,cat,rs,Counter
import shutil
book=vocabulary()
cards=[start([w]) for w in sorted(book)]
from p2_cue_merge import design,audit
combos=design(book)
print("combined probes",len(combos),flush=True)
batch=e.batch(cards+[start(list(x)) for x in combos],rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
runs=batch[:len(cards)]
audit(book,dict(zip(sorted(book),runs,strict=True)),combos,batch[len(cards):])
print(Counter(len(f["results"]) for f in runs))
print(Counter(r["state"] for f in runs for r in f["results"]))
by={}
for w,f in zip(sorted(book),runs,strict=True):
    routes=tuple(sorted(r["route"] for r in f["results"]))
    by.setdefault(tuple(sorted(book[w])),set()).add(routes)
print("variable groups",sum(len(v)>1 for v in by.values()),"route sets",len(set.union(*by.values())))
assert len(cards)==len(runs)==248 and all(f["results"] for f in runs)
assert Counter(r["state"] for f in runs for r in f["results"])=={"U":388}
assert all(not r.get("candidate") and not r.get("documentary_outlet") for f in runs for r in f["results"])
assert all(len(v)==1 for v in by.values()) and len(set.union(*by.values()))==len(by)==132
from p2_protocol import session
def forbidden(_):raise AssertionError("unknown cue reached respondent")
for seeds,missed in [(["未记录是否有汗"],[1]),(["头痛","未记录是否有汗"],[2])]:
    assert session(seeds,forbidden)==dict(stop="unrecognized_cue",unmatched_positions=missed,audit=[],receipts=[])
print("unknown and mixed inputs explicitly stopped")
def first(payload):
    assert set(payload)=={"question","token"}
    return None
assert session([" 项背强 "],first)==dict(stop="quit",audit=[],receipts=[])
print("recognized padded cue reached first question")
from p2_entry import report
report(book,dict(zip(sorted(book),runs,strict=True)))
