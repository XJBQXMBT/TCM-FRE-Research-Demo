"""Isolated counterfactual questions, only on synthetic cards."""
from copy import deepcopy
from p3_questions import walk_unknown
from p2_protocol import respond
from p2_space import digest
from v1_live import e,rs,cat,shutil,start

def solve(cards):
    return e.batch(deepcopy(cards),rs,cat,shutil.which("lean"),True,True,
                   e.old15(),e.temporal_registrations())

def explore(card,frame,prior=()):
    snapshot=digest([card,frame])
    questions,stop=walk_unknown(card,frame,prior)
    variants=[]
    seen=set(prior)
    for t in questions:
        for sign in "YNC":
            updated,_,proof=respond(card,frame,seen,dict(token=t["token"],answer=sign))
            if t!=proof:raise ValueError("changed question")
            variants.append(updated)
        _,seen,_=respond(card,frame,seen,dict(token=t["token"],answer="U"))
    frames=solve(variants) if variants else []
    if len(frames)!=len(variants):raise ValueError("missing simulation")
    result=[]
    for i,t in enumerate(questions):
        changes={}
        for j,sign in enumerate("YNC"):
            f=frames[3*i+j]
            states=[]
            for route,loc,span in t["sources"]:
                rows=[r for r in f["results"] if r["route"]==route and e.source_locator(r["source"])==loc]
                if len(rows)!=1:raise ValueError("ambiguous affected route")
                states.append([route,rows[0]["state"]])
            changes[sign]=dict(owners=states,clarify=any(r["state"] in ("C","X") for r in f["results"]))
        changes["U"]=dict(next_key=questions[i+1]["key"] if i+1<len(questions) else None)
        result.append(dict(key=t["key"],question=t["question"],outcomes=changes))
    if digest([card,frame])!=snapshot:raise ValueError("input changed")
    return dict(simulation_only=True,after_all_unknown=stop,questions=result)

if __name__=="__main__":
    import json,sys
    from p2_cues import vocabulary,inspect_cue
    seeds=sys.argv[2:]
    book=vocabulary()
    if not 1<=len(seeds)<=3 or not all(inspect_cue(s,book)["exact"] for s in seeds):
        raise SystemExit("仅接受一至三个登记检索词")
    c=start([s.strip() for s in seeds])
    f,=solve([c])
    print(json.dumps(explore(c,f),ensure_ascii=False))
