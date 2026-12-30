from v1_live import admit_step,json


keys=("initial_shanghan_context","initial_diarrhea_persists","initial_epigastric_pi_hard",
      "post_purge_diarrhea_persists","followup_diarrhea_relative")
def check(card,frame,a):
    for change in (dict(ref="other"),dict(assessment="other"),dict(at=a["at"]-1)):
        try:admit_step(card,frame,json.dumps(dict(a,**change)))
        except ValueError:continue
        raise AssertionError((a["key"],change))
    return 3

if __name__=="__main__":
    from v1_cohort import INDICES,sessions
    from v1_live import e,rs,cat,shutil
    jobs=[]
    for i in INDICES:
        s=sessions[i][1]
        c=s["initial"]
        for a in s["answers"]:
            if not a:continue
            if a["key"] in keys:jobs.append((c,a))
            c=dict(c,records=c["records"]+[a])
    frames=e.batch([c for c,_ in jobs],rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
    n=0
    for (c,a),f in zip(jobs,frames,strict=True):
        assert admit_step(c,f,json.dumps(a))==dict(c,records=c["records"]+[a])
        n+=check(c,f,a)
    assert n==15 and {a["key"] for _,a in jobs}==set(keys)
    print("159 accepted",len(jobs),"rejected",n)
