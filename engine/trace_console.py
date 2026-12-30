"""Interactive synthetic trace viewer. No answer injection; step within a recorded session."""
from agenda import *
from v1_scopes import groups
labels={"ask":"待补","closed":"本支关闭","matched":"文献指向","candidate":"研究候选",
        "interpretation_pending":"解释待核","documentary_endpoint":"外治资料",
        "conflict":"证据冲突","readings_diverge":"读法分歧","rejected":"本支拒绝"}
def scope(q):
    phase=q.get("phase")
    label={"CURRENT":"当前评估","BEFORE":"先前","EVENT":"事件","LINK":"关系",
           "COURSE_CONTEXT":"病程语境","HISTORICAL_BOUND":"既往绑定"}.get(phase,phase or "时段未编码，按原问题核对")
    binding={k:q[k] for k in ("assessment","binding","evidence_role","value","exact_value","permitted_values") if k in q}
    return label+"  "+json.dumps(binding,sort_keys=True,ensure_ascii=False)
def explain(frame):
    pending=agenda(frame)
    states={r["state"] for r in frame["results"]}
    if "C" in states:return "需澄清冲突"
    if "X" in states:return "需复核读法"
    if pending:return "记录结束，仍有待补分支"
    if "U" in states:return "仍缺证，未生成问题"
    if not states:return "未召回路线"
    return "当前无待答问题"

def ending(f):
    tags=[]
    blockers=[r["route"] for r in f["results"] if r["state"] in ("C","X")]
    for r in f["results"]:
        if r["status"]=="ask":
            reason=("仍待补，未排除。会话暂停于 "+" / ".join(blockers)
                    if blockers else "仍缺证据，记录结束")
        elif r["status"]=="interpretation_pending":reason="解释待核，不自动补成事实"
        elif r["status"]=="conflict":reason="冲突未澄清"
        elif r["status"]=="readings_diverge":reason="读法分歧，不选优"
        elif r["status"]=="documentary_endpoint":reason="仅外治文献资料"
        else:reason=labels[r["status"]]
        if r["route"].startswith("bulk-") and r.get("candidate"):
            from v1_readout import direction
            reason=direction(r["role"])
        tags.append(r["route"]+"  "+reason)
    return tags
def render(f):
    lines=[]
    for r in f["results"]:
        src=r["source"]
        loc=src if isinstance(src,str) else src.get("location") or ("§"+str(src["clause"]) if "clause" in src else r["route"])
        target=r.get("candidate") or r.get("documentary_outlet") or ""
        label=labels[r["status"]]
        if r["route"].startswith("bulk-") and r.get("candidate"):
            from v1_readout import direction
            label=direction(r["role"])
        lines.append(f'{r["route"]}  {loc}  {label}  {target}')
    for state,owners in agenda(f):
        for block in groups({"results":owners}):
            q=block[0]["next"]
            text,bound=q["text"],scope(q)
            routes=" / ".join(r["route"] for r in block)
            lines.append({"C":"澄清","U":"补证","X":"读法复核"}[state]+"  "+routes+"  "+text+"  "+bound)
    return lines
def sessions():
    for w in e.read(D/"release-ledger.json")["waves"]+["prior15"]:
        for j,s in enumerate(e.read(D.parent/(D.name+"-traces")/(w+".json")),1):
            yield f"{w}.{j}",s
if __name__=="__main__":
    if sys.argv[2]=="--pair":
        if len(sys.argv)!=5:raise SystemExit("--pair XU113-xxx XU113-yyy")
        import runpy
        del sys.argv[2]
        runpy.run_module("v1_pair_lookup",run_name="__main__")
        raise SystemExit(0)
    if sys.argv[2]=="--live":
        from v1_live import live
        live(sys.argv[3:],render,explain)
        raise SystemExit(0)
    from replay_root import check
    snapshot=check(sessions())
    if sys.argv[2]=="--check":
        counts=collections.Counter()
        for k,s in snapshot:
            counts["sessions"]+=1
            final=s["frames"][-1]
            assert len(ending(final))==len(final["results"])
            counts["open"]+=bool(agenda(final))
            counts["mixed"]+=len(set(r["status"] for r in final["results"]))>1
            for f in s["frames"]:
                lines=render(f)
                counts["frames"]+=1
                for r in f["results"]:
                    if r.get("next"):assert any(r["next"]["text"] in line and r["route"] in line and scope(r["next"]) in line for line in lines)
        print(counts)
    else:
        s=dict(snapshot)[sys.argv[2]]
        print("冻结合成回放，非处方",s["initial"]["seed"])
        if "--receipt" in sys.argv:
            from v1_receipt import replay
            verified=replay(snapshot,sys.argv[2])
            from v1_adapter_receipt import adapter_rows
            adapters=adapter_rows(snapshot,sys.argv[2])
            print("声明式末帧 · Lean 直接回执",len(verified))
            for sid,r,c in verified:
                print(c["archive_depth"],c["rule"],"§",c["clause"],"截止",c["cutoff"],labels[r["status"]],r["candidate"] or "")
                print(json.dumps(c["reply"]["rows"][0]["slots"],ensure_ascii=False))
            print("适配器末帧 · 重放核对，无整链证明",len(adapters))
            for sid,r,depth,cutoff in adapters:
                print(depth,r["route"],"截止",cutoff,labels[r["status"]],r.get("candidate") or r.get("documentary_outlet") or "")
                print("来源",e.source_locator(r["source"]))
                if r["route"]=="104":
                    print("选中事件记录",r["public_scope"]["selected_doc_ids"])
                    print("条件证据",r["source_result"]["evidence"])
            if not (verified or adapters):print("没有回执")
            print(explain(s["frames"][-1]))
            if "--analysis" in sys.argv:
                from v1_supplement import supplement
                print(*supplement(sys.argv[2],s),sep="\n")
            raise SystemExit(0)
        if "--queue" in sys.argv:
            from v1_queue import snapshot
            print("按路线列首次出现的问题，已列出不代表已回答")
            for n,(_,_,turn,blocks) in enumerate(snapshot(s)):
                for code in turn:
                    owner=blocks[code]
                    q=owner["next"]
                    print(n,code,owner["route"],q["text"],scope(q))
            print(explain(s["frames"][-1]),*ending(s["frames"][-1]),sep="\n")
            raise SystemExit(0)
        for n,f in enumerate(s["frames"]):
            print(n,*render(f),sep="\n")
            if n+1==len(s["frames"]):
                print("回放末帧",explain(f),*ending(f),sep="\n")
                break
            if "--all" not in sys.argv and input("回车继续，q退出 ")=="q":break
            a=f.get("answer")
            print("回放记录", (a["key"],a["state"]) if a else "未记")
