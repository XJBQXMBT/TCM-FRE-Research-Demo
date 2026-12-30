from v1_live import admit_step,json


def check(card,frame,a):
    if a["key"] in ("song67_prior_emesis_or_purge_actual","song357_actual_major_purgation"):return 0
    other=next(r["ref"] for r in card["records"] if r["ref"] and r["ref"]!=a["ref"]) if any(
        r["ref"] and r["ref"]!=a["ref"] for r in card["records"]) else "foreign"
    try:admit_step(card,frame,json.dumps(dict(a,ref=other)))
    except ValueError:return 1
    raise AssertionError(a["key"])

if __name__=="__main__":
    from v1_cohort import INDICES,sessions
    from v1_live import e,rs,cat,shutil
    jobs=[]
    for i in INDICES:
        s=sessions[i][1]
        c=s["initial"]
        for a in s["answers"]:
            if not a:continue
            if a["key"].startswith(("song67_","song357_")):jobs.append((c,a))
            c=dict(c,records=c["records"]+[a])
    frames=e.batch([c for c,_ in jobs],rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
    n=0
    for (c,a),f in zip(jobs,frames,strict=True):
        assert admit_step(c,f,json.dumps(a))==dict(c,records=c["records"]+[a])
        n+=check(c,f,a)
    assert n==18 and len(jobs)==20
    print("67/357 accepted",len(jobs),"rejected",n)
