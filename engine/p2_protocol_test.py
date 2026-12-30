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
