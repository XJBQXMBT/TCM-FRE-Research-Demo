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
            pending={}
            for route,loc,span in t["sources"]:
                rows=[r for r in f["results"] if r["route"]==route and e.source_locator(r["source"])==loc]
                if len(rows)!=1:raise ValueError("ambiguous affected route")
                states.append([route,rows[0]["state"]])
                q=rows[0].get("next")
                if rows[0]["state"]=="U" and q:
                    pending[route]=q.get("text") or q["key"]
            changes[sign]=dict(owners=states,pending=pending,clarify=any(r["state"] in ("C","X") for r in f["results"]))
        changes["U"]=dict(next_key=questions[i+1]["key"] if i+1<len(questions) else None)
        result.append(dict(key=t["key"],question=t["question"],outcomes=changes))
    if digest([card,frame])!=snapshot:raise ValueError("input changed")
    return dict(simulation_only=True,after_all_unknown=stop,questions=result)

def explain(preview):
    """Render only the computed route states. No formula ranking or approval."""
    labels={"Y":"条件满足（模拟）","U":"仍缺证","N":"该路关闭","C":"证据冲突","X":"读法分歧"}
    out=[]
    questions=preview["questions"]
    for i,q in enumerate(questions):
        out.append(("当前可问" if not i else "前面各问均未记时可问")+"　"+q["question"])
        for sign,word in (("Y","有"),("N","无"),("C","冲突")):
            branch=q["outcomes"][sign]
            out.append("  "+word+("（先澄清）" if branch["clarify"] else ""))
            for route,state in branch["owners"]:
                hint=branch["pending"].get(route)
                out.append("    "+route+"　"+labels[state]+("，待核 "+hint if hint and not branch["clarify"] else ""))
        key=q["outcomes"]["U"]["next_key"]
        out.append("  未记　"+("可换问下一项" if key else "保留未知，转表单复核其他条件"))
    return "\n".join(out)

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
