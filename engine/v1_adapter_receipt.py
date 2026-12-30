"""Replay adapter endpoints through frozen public entry, not a Lean display theorem."""
from plan_data import *
from replay_root import check
import shutil

def adapter_rows(snapshot,selected=None):
    jobs=[]
    for sid,s in snapshot:
        if selected and sid!=selected:continue
        rows=[x for x in s["frames"][-1]["results"] if not x["route"].startswith("bulk-")]
        if rows:
            answers=[f["answer"] for f in s["frames"] if f.get("answer")]
            jobs.append((sid,dict(s["initial"],records=s["initial"]["records"]+answers),rows))
    if not jobs:return []
    runs=e.batch([c for _,c,_ in jobs],rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
    outrows=[]
    for (sid,card,old),run in zip(jobs,runs,strict=True):
        fresh=[x for x in run["results"] if not x["route"].startswith("bulk-")]
        if len(fresh)!=len(old):raise ValueError(sid)
        for x,y in zip(old,fresh):
            depth=compare(x,y)
            outrows.append((sid,y,depth,card["frame"]["cutoff"]))
    return outrows

def compare(old,fresh):
    if e.canonical(old)==e.canonical(fresh):
        if old["route"]=="104":
            native=fresh["source_result"]
            if fresh["kernel"]["status"]!="ok" or native["candidate"]!=fresh["candidate"] or native["status"]!=fresh["status"]:
                raise ValueError("104 内外状态不一致")
            if not {"trace","withheld"}<=fresh["scope_audit"].keys():raise ValueError("104 范围审计缺失")
            picked=fresh["public_scope"]["selected_doc_ids"]
            if fresh["candidate"] and not picked:raise ValueError("104 未绑定")
            return "104分字段回执一致"
        return "轨迹字段一致" if "source_trace" in old else "双方无轨迹字段"
    if "source_trace" not in old and "source_trace" in fresh:
        if e.canonical(old)==e.canonical({k:v for k,v in fresh.items() if k!="source_trace"}):
            return "仅归档摘要一致"
    raise ValueError("适配器回执不一致，停止展示")

if __name__=="__main__":
    from trace_console import sessions
    snap=check(sessions())
    # Reuse the local replay only for regression. The console always runs live.
    if "--cached-check" in sys.argv:
        archived=[(sid,r) for sid,s in snap for r in s["frames"][-1]["results"] if not r["route"].startswith("bulk-")]
        values=[]
        for (sid,r),(key,fresh,_,cutoff) in zip(archived,e.read(out/"v1-adapter-diff.json"),strict=True):
            assert sid==key
            values.append((sid,fresh,compare(r,fresh),cutoff))
    else:
        values=adapter_rows(snap)
    levels=collections.Counter()
    for sid,r,level,cutoff in values:
        levels[level]+=1
        if r["route"]=="104":
            altered=dict(r,public_scope=dict(r["public_scope"],selected_doc_ids={"F":"wrong"}))
            try:compare(r,altered)
            except ValueError:pass
            else:raise AssertionError("104 ID")
        for k in ("route","state","source","candidate"):
            try:compare(r,dict(r,**{k:"__changed__"}))
            except ValueError:pass
            else:raise AssertionError(k)
    print(levels)
    assert levels=={"轨迹字段一致":471,"104分字段回执一致":11,"仅归档摘要一致":154}


def live_adapters(card,frame):
    """Re-evaluate current visible outputs; never accept historical summary fallback."""
    rows=[r for r in frame["results"] if not r["route"].startswith("bulk-")]
    if not any(r.get("candidate") or r.get("documentary_outlet") for r in rows):return []
    replay=adapter_rows([("live",dict(initial=card,frames=[dict(results=rows)]))])
    receipts=[]
    for original,(_,fresh,depth,cutoff) in zip(rows,replay,strict=True):
        if e.canonical(original)!=e.canonical(fresh):raise ValueError("实时轨迹不完整")
        if not (fresh.get("candidate") or fresh.get("documentary_outlet")):continue
        item=dict(route=fresh["route"],source=e.source_locator(fresh["source"]),cutoff=cutoff,
                  candidate=fresh.get("candidate"),documentary=fresh.get("documentary_outlet"),depth=depth)
        if fresh["route"]=="104":
            selected=fresh["public_scope"]["selected_doc_ids"]
            visible={x["id"] for x in card["records"] if x["visible"]<=cutoff and
                     all(x[k]==card["frame"][k] for k in ("case","course"))}
            if not set(selected.values())<=visible:raise ValueError("无对应可见记录")
            item.update(selected=selected,evidence=fresh["source_result"]["evidence"])
        else:item["trace"]=fresh.get("source_trace")
        receipts.append(item)
    return receipts
