"""Reproduce the synthetic 149 boundary without private session files."""
from v1_live import start_args,admit_step,json,e,rs,cat,shutil
from v1_trial import trial
def check():
    card=start_args(["--frame","100","115","心下满"])
    keys=["actual_other_purge","independent_post_purge_review","post_purge_epigastric_full",
          "post_purge_epigastric_pain","post_purge_epigastric_hard"]
    records=[dict(id=f"obs{i}",key=k,state=sign,case="synthetic-live",course="course-one",
                  assessment="now" if i else "",at=100 if i else 75,visible=103 if i else 78,
                  ref="event1",value=None) for i,(k,sign) in enumerate(zip(keys,"YYYNN",strict=True))]
    prior,t=e.old15(),e.temporal_registrations()
    cards=[dict(card,records=records[:i]) for i in range(6)]
    cards.extend(dict(card,records=records[:i]+records[i+1:]) for i in range(5))
    cards.append(dict(card,records=records+[dict(records[-1],id="extra",state="Y")]))
    from v1_subsets import complete,certify
    indices=complete(cards,card,records)
    runs=e.batch(cards,rs,cat,shutil.which("lean"),True,True,prior,t)
    rows=[next(r for r in f["results"] if r["route"]=="149") for f in runs]
    certify(indices,rows)
    rows=rows[:12]  # Original prefix, deletion and conflict assertions below.
    print("prefix, omissions, conflicting input", [r["state"] for r in rows],flush=True)
    for i,a in enumerate(records):
        assert admit_step(cards[i],runs[i],json.dumps(a))==cards[i+1]
    assert rows[5]["candidate"]=="半夏泻心汤" and rows[5]["state"]=="Y"
    assert all(not r.get("candidate") and r["state"]!="Y" for r in rows[6:])
    for f in [dict(results=[dict(rows[4],state="C")]),dict(results=[rows[4],dict(rows[4],state="C")])]:
        try:admit_step(cards[4],f,json.dumps(records[-1]))
        except ValueError:pass
        else:raise AssertionError("conflict accepted")
    result=trial(cards[3],runs[3],records[3:],prior,t)
    print("strict tail",len(result["适配器补证"]),flush=True)
    assert [r["state"] for r in rows]==list("UUUUXYUUUUXC")
    assert not result["适配器补证"]
    item,=result["单删出现分歧，未计严格补证"]
    assert item["route"]=="149" and item["without"]=={"obs3":"U","obs4":"X"}
    pain,hard=item["逐项删除"]
    assert pain["删除"]==keys[3] and pain["状态"]=="U"
    assert hard["删除"]==hard["追问"]==keys[4] and hard["状态"]=="X"
    assert hard["读法"]=={"full_and_no_pain":"Y","also_explicit_no_hardness":"U"}
    assert item["原状态"]["状态"]=="U" and item["补齐"]["状态"]=="Y"
    print(json.dumps(item,ensure_ascii=False))
    print("5/5 withheld, 4 missing, 1 divergence; conflict protected")
    return rows,result
if __name__=="__main__":check()
