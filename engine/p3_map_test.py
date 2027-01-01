"""Independent expectations for the isolated comparison entry."""
from p3_map import start,solve,explore,respond,digest
from p2_space import prompt

c=start(["项背强"])
seen=set()
for key in ("taiyang_context","observed_neck_back_stiffness"):
    f,=solve([c])
    t,_=prompt(c,f,seen)
    assert t["key"]==key
    c,seen,_=respond(c,f,seen,dict(token=t["token"],answer="有"))
f,=solve([c])
before=digest([c,f])
preview=explore(c,f)
assert digest([c,f])==before and preview["simulation_only"] is True
assert "receipts" not in preview
q,=preview["questions"]
assert q["key"]=="actual_sweat"
a,b="bulk-xu113-017-r14_1","bulk-xu113-026-r31_1"
for sign,expected in (("Y",{a:"U",b:"N"}),("N",{a:"N",b:"U"}),("C",{a:"C",b:"C"})):
    result=q["outcomes"][sign]
    assert len(result["owners"])==2 and dict(result["owners"])==expected
    assert result["clarify"]==(sign=="C")
assert q["outcomes"]["U"]=={"next_key":None}
assert all(x["state"]=="U" for x in f["results"])
print("14/31 actual_sweat Y=UN N=NU U=UU C=CC unchanged")

c=start(["心下痞满","项背强"])
f,=solve([c])
first,second=explore(c,f)["questions"]
assert first["key"]=="taiyang_context"
assert first["outcomes"]["U"]["next_key"]==second["key"]=="epigastrium_pi_explicit"
assert all(q["outcomes"]["C"]["clarify"] for q in (first,second))
print("unknown advances, conflicts stop, no real observations submitted")
