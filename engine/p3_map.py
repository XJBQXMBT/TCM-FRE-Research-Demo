"""Isolated counterfactual questions, only on synthetic cards."""
from copy import deepcopy
from p3_questions import walk_unknown
from p2_protocol import respond
from p2_space import digest
from v1_live import e,rs,cat,shutil,start

def solve(cards):
    return e.batch(deepcopy(cards),rs,cat,shutil.which("lean"),True,True,
                   e.old15(),e.temporal_registrations())

def effect(pairs):
    """Classify aligned owner results only. No clinical preference or scoring."""
    values=set(pairs)
    if not values or any(len(x)!=2 or set(x)-set("YNU") for x in values):
        return "clarify"
    if values=={"YY"}:return "known_only"
    if any(x in values for x in ("NY","NU")) and any(x in values for x in ("YN","UN")):
        return "opposite"
    if all(x[0]==x[1] for x in values):return "unchanged"
    if len(pairs)==1:return "single"
    if len(values)==1 and "N" in next(iter(values)):return "joint"
    return "mixed"

LABELS={"known_only":"只需明确记录，正反均满足本问所属路线",
        "opposite":"可鉴别，正反回答分别关闭不同路线",
        "joint":"共同筛选，多条路线同向变化",
        "single":"单路补证，不足以比较两方",
        "mixed":"不同路线反应不同，需逐条查看",
        "unchanged":"正反均未改变所属路线间的差异",
        "clarify":"需澄清，暂不比较"}

def collateral(frame,updated,ticket):
    def index(data):
        rows=data["results"]
        out={r["route"]:(e.source_locator(r["source"]),r["state"]) for r in rows}
        if len(out)!=len(rows):raise ValueError("duplicate route and source")
        return out
    first,last=index(frame),index(updated)
    owners={route for route,loc,_ in ticket["sources"]}
    if (first.keys()!=last.keys() or any(first[r][0]!=last[r][0] for r in first)
        or any(r not in first or first[r][0]!=loc for r,loc,_ in ticket["sources"])):
        raise ValueError("changed route scope")
    return [[route,loc,old,last[route][1]] for route,(loc,old) in first.items()
            if route not in owners and old!=last[route][1]]

def affected_effect(changes):
    if any(changes[s]["clarify"] for s in "YN"):return "clarify"
    baseline={}
    sides=[]
    for s in "YN":
        side=dict(changes[s]["owners"])
        for route,_,before,after in changes[s]["other_changes"]:
            if route in side or baseline.setdefault(route,before)!=before:
                raise ValueError("inconsistent comparison")
            side[route]=after
        sides.append(side)
    y,n=sides
    return effect([y.get(r,baseline.get(r,""))+n.get(r,baseline.get(r,"")) for r in sorted(y.keys()|n.keys())])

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
            changes[sign]=dict(owners=states,other_changes=collateral(frame,f,t),pending=pending,
                               clarify=any(r["state"] in ("C","X") for r in f["results"]))
        changes["U"]=dict(next_key=questions[i+1]["key"] if i+1<len(questions) else None)
        pairs=[]
        for (a,y),(b,n) in zip(changes["Y"]["owners"],changes["N"]["owners"],strict=True):
            if a!=b:raise ValueError("misaligned owners")
            pairs.append(y+n)
        role="clarify" if any(changes[k]["clarify"] for k in "YN") else effect(pairs)
        result.append(dict(key=t["key"],question=t["question"],outcomes=changes,effect=role,
                           affected_effect=affected_effect(changes)))
    if digest([card,frame])!=snapshot:raise ValueError("input changed")
    return dict(simulation_only=True,after_all_unknown=stop,questions=result)

def explain(preview):
    """Render only the computed route states. No formula ranking or approval."""
    labels={"Y":"条件满足（模拟）","U":"仍缺证","N":"该路关闭","C":"证据冲突","X":"读法分歧"}
    out=[]
    questions=preview["questions"]
    for i,q in enumerate(questions):
        out.append(("当前可问" if not i else "前面各问均未记时可问")+"　"+q["question"])
        out.append("  提问来源范围　"+LABELS[q["effect"]])
        if q.get("affected_effect",q["effect"])!=q["effect"]:
            out.append("  计入其他受影响路线后　"+LABELS[q["affected_effect"]])
        for sign,word in (("Y","有"),("N","无"),("C","冲突")):
            branch=q["outcomes"][sign]
            out.append("  "+word+("（先澄清）" if branch["clarify"] else ""))
            for route,state in branch["owners"]:
                hint=branch["pending"].get(route)
                out.append("    "+route+"　"+labels[state]+("，待核 "+hint if hint and not branch["clarify"] else ""))
            for route,loc,old,new in branch.get("other_changes",[]):
                out.append(f"    同次回答另影响 {route}（{loc}）{labels[old]} → {labels[new]}")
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
