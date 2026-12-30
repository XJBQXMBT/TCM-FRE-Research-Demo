from p2_protocol import *
def check(q):
    assert set(q)=={"question","token"}
    print(q["question"],flush=True)
    return dict(token=q["token"],answer="有")
result=session(["项背强"],check)
print(result["stop"],[r["route"] for r in result["receipts"]],flush=True)
assert [r["route"] for r in result["receipts"]]==["bulk-xu113-017-r14_1"]
ticket=result["audit"][0]["ticket"]
p=candidate(ticket,dict(token=ticket["token"],state="Y",version="mock-v1",source="synthetic",span=[0,1]),"有")
assert p["raw"]=="有" and p["review"]=="pending"
for bad in (p,dict(p,review="approved"),dict(token=p["token"],answer="没有记录汗出")):
    try:respond(None,None,None,bad)
    except ValueError:continue
    raise AssertionError("model wrote fact")
print("pending isolation OK")

def no_sweat(q):
    return dict(token=q["token"],answer="无" if "汗出" in q["question"] else "有")
other=session(["项背强"],no_sweat)
assert result["stop"]==other["stop"]=="complete"
assert [r["route"] for r in other["receipts"]]==["bulk-xu113-026-r31_1"]
assert len(result["audit"])==len(other["audit"])==4
assert [r["ticket"] for r in result["audit"][:3]]==[r["ticket"] for r in other["audit"][:3]]
assert [r["answer"] for r in other["audit"]]==["有","有","无","有"]
assert other["audit"][2]["ticket"]["key"]=="actual_sweat"
print("two certified branches, same first three questions")

# Replay a complete operator path in proposal mode. It must not issue a receipt.
def terminal(prefix):
    def forbidden(_):raise AssertionError("unexpected generator call")
    return session(["项背强"],None,proposal_only=(None,None,forbidden),trusted_prefix=prefix)
path=tuple(dict(token=x["ticket"]["token"],answer=x["answer"]) for x in result["audit"])
finished=terminal(path)
assert finished==dict(stop="complete",audit=result["audit"],receipts=[])
conflict=(dict(path[0],answer="冲突"),)
stopped=terminal(conflict)
assert stopped["stop"]=="clarify" and not stopped["receipts"] and len(stopped["audit"])==1
for extra in (conflict+path[:1],path+path[:1]):
    try:terminal(extra)
    except ValueError as err:assert str(err)=="unconsumed prefix",err
    else:raise AssertionError("surplus answer ignored")
print("complete and conflict stop without proposal receipts, both reject extra answers")
