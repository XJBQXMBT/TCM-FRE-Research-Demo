from v1_live import admit_step,json
from v1_form import enter,options

def check(card,frame,a):
    if not a["key"].startswith(("song158_","song163_")) or a["key"] in (
            "song158_first_completed_purgation","song163_first_actual_purge"):return 0
    seq=iter([str(options(frame).index(a["key"])+1),a["state"],a["id"],a["assessment"],
              str(a["at"]),str(a["visible"]),":1",a["value"] or "","OK"])
    assert enter(card,frame,lambda _:next(seq),lambda *args:None)==dict(card,records=card["records"]+[a])
    invalid=[dict(a,ref="foreign")]
    if a["key"]=="song163_repeat_actual_purge":invalid.append(dict(a,assessment=a["ref"]))
    for record in invalid:
        try:admit_step(card,frame,json.dumps(record))
        except ValueError:continue
        raise AssertionError(a["key"])
    return len(invalid)

if __name__=="__main__":
    from v1_cohort import INDICES,sessions
    from v1_live import e,rs,cat,shutil
    jobs=[]
    for i in INDICES:
        s=sessions[i][1]
        c=s["initial"]
        for a in s["answers"]:
            if not a:continue
            if a["key"].startswith(("song158_","song163_")):jobs.append((c,a))
            c=dict(c,records=c["records"]+[a])
    frames=e.batch([c for c,_ in jobs],rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
    n=0
    for (c,a),f in zip(jobs,frames,strict=True):
        assert admit_step(c,f,json.dumps(a))==dict(c,records=c["records"]+[a])
        n+=check(c,f,a)
    assert n==18 and len(jobs)==19
    print("158/163 accepted",len(jobs),"rejected",n)
