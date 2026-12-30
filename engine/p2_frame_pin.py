"""Compare synthetic route states and full next-question objects, preserving multiplicity."""
from p2_space import digest

def projection(frame):
    return sorted(digest([r["route"],r["state"],r.get("status"),r.get("next"),
                          r.get("candidate"),r.get("documentary_outlet")]) for r in frame["results"])

def stamp(rows):
    return digest(sorted((sid,n,v) for (sid,n),v in rows.items()))

PIN="d716e36bd9b734c106b1ff02129b7211d5a90a77708507313906f0b06215f67e"

def check(jobs,runs):
    from copy import deepcopy
    rows={(sid,n):projection(runs[pos+n]) for sid,pos,answers in jobs for n in range(len(answers)+1)}
    assert len(rows)==len(runs)==936 and sum(map(len,rows.values()))==2402
    assert stamp(rows)==PIN
    frame=next(f for f in runs if sum(x["route"]=="233" for x in f["results"])==2)
    orig=projection(frame)
    assert projection(dict(results=frame["results"][::-1]))==orig
    for field in ("state","next","documentary_outlet","route","status","candidate"):
        bad=deepcopy(frame)
        r=next(x for x in bad["results"] if x["route"]=="233")
        r[field]="altered"
        assert projection(bad)!=orig
    assert projection(dict(results=frame["results"][:-1]))!=orig
    print("936 historical steps, 2402 matching result rows, 7 changes detected")
