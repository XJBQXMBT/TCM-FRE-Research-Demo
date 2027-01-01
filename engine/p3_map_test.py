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

import json
from p2_guided import guided
def guided_preview(cues,answers):
    lines=iter([*answers,"/map","/"])
    previews=[]
    def show(*parts):
        if str(parts[0]).startswith("仅合成预览"):previews.append(json.loads(parts[1]))
    result=guided(cues,lambda _:next(lines),show)
    assert result["stop"]=="quit" and len(result["audit"])==len(answers)
    assert not result["receipts"] and len(previews)==1
    return result,previews[0]
result,again=guided_preview(["项背强"],["有","有"])
assert again==preview and sum(len(a["records"]) for a in result["audit"])==2
result,remaining=guided_preview(["心下痞满","项背强"],["未记"])
assert remaining["questions"]==[second] and not result["audit"][0]["records"]
print("guided map preserves prior observations and deferrals")

from p3_map import explain
assert set(preview["questions"][0]["outcomes"]["Y"]["pending"])=={a}
assert set(preview["questions"][0]["outcomes"]["N"]["pending"])=={b}
lines=explain(preview)
assert lines.count("待核 ")==2 and lines.count("该路关闭")==2 and "先澄清" in lines
print(lines)

from p3_map import effect
assert preview["questions"][0]["effect"]=="opposite"
assert first["effect"]==second["effect"]=="joint"
for pairs,want in [(["YY"],"known_only"),(["UU"],"unchanged"),(["YN"],"single"),
                   (["UN","YN"],"mixed"),(["CN","NU"],"clarify"),(["NY","UN"],"opposite")]:
    assert effect(pairs)==effect(pairs[::-1])==want
print("direction categories checked, owner order irrelevant")

from p3_map import collateral,explain
from copy import deepcopy
other=deepcopy(f)
other["results"][0]["state"]="N"
blank={"sources":[]}
delta,=collateral(f,other,blank)
assert delta[2:]==["U","N"]
assert collateral(f,other,{"sources":[(delta[0],delta[1],None)]})==[]
for bad,ticket in [(f,{"sources":[(delta[0],{"wrong":True},None)]}),
                   (dict(results=f["results"]*2),blank),
                   (dict(results=f["results"][:-1]),blank)]:
    try:collateral(f,bad,ticket)
    except ValueError:pass
    else:raise AssertionError("scope change accepted")
mock=deepcopy(preview)
mock["questions"][0]["outcomes"]["N"]["other_changes"]=[delta]
assert delta[0] in explain(mock) and explain(mock)!=explain(preview)
print("collateral visibility, wrong locator, duplicate and missing routes checked")

from p3_map import affected_effect
toy={"Y":dict(owners=[("a","U")],other_changes=[["b",{}, "U","N"]],clarify=False),
     "N":dict(owners=[("a","N")],other_changes=[],clarify=False)}
assert affected_effect(toy)=="opposite"
toy["N"]["clarify"]=True
assert affected_effect(toy)=="clarify"
assert q["affected_effect"]==q["effect"]=="opposite"
print("owner and affected scopes independently checked")
