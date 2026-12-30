"""Join optional research artifacts to a verified archive by route AND session."""
from plan_data import cat,e,out
from collections import Counter
from trace_console import scope,sessions
from replay_root import check

from functools import lru_cache
read_once=lru_cache(maxsize=5)(e.read)

def supplement(sid,s,folder=out):
    records=[f["answer"] for f in s["frames"] if f.get("answer")]
    active={(r["route"],r["candidate"]) for r in s["frames"][-1]["results"] if r["state"]=="Y" and r.get("candidate")}
    if not active:return ["无具名出口，不推断其他规则均关闭。"]
    lines=["历史合成分析 · 未重新认证辅助文件，不作为当前指向"]
    for filename in ("v1-reduced.json","v1-prompts.json"):
        path=folder/filename
        if not path.is_file():
            lines.append("未加载 "+filename)
            continue
        found=0
        for item in read_once(path):
            if filename=="v1-reduced.json":
                if item["sid"]!=sid:continue
                pair=item["route"],cat[item["key"]]["name"]
                if pair not in active:raise ValueError("wrong archived support route")
                support=item["support"]
                if sorted(support+item["removed"])!=list(range(len(records))) or set(item["tests"])!=set(map(str,support)):
                    raise ValueError("support index mismatch")
                lines.append(pair[0]+" 单删对照（同一条件集，非全局最小）")
                for i in support:
                    state=item["tests"][str(i)]
                    lines.append(f'{records[i]["key"]} {records[i]["state"]} → 删除后 '+{"U":"待补","X":"读法待核"}[state])
            else:
                left,route,source,n,key,sign,_,_=item["context"]
                if source!=sid:continue
                if (route,cat[left]["name"]) not in active:raise ValueError("wrong contrast owner")
                a=s["frames"][n]["answer"]
                if (a["key"],a["state"])!=(key,sign):raise ValueError("different transition")
                q=item["question"]
                lines.append(f'转折帧 {n+1} 扩展检索 · {item["other"]} {cat[item["other"]]["name"]} {item["route"]} {q["text"]} {scope(q)} {item["notice"]}')
            found+=1
        if not found:lines.append(filename+" 本会话无记录，不作排除")
    files=[folder/f"v1-prefix-{j}.json" for j in range(3)]
    if not all(p.exists() for p in files):
        lines.append("未加载完整转折实验，不推断排除或共同命中")
        return lines
    matched={}
    for path in files:
        for row,pre,post in read_once(path):
            left,route,source,n,key,sign,_,_=row
            if source!=sid:continue
            a=s["frames"][n]["answer"]
            if (route,cat[left]["name"]) not in active or post[left]!=["Y",route] or (a["key"],a["state"])!=(key,sign):
                raise ValueError("inconsistent reference")
            for other,(state,target) in post.items():
                if other==left:continue
                record=(state,target,pre[other][0],n,key,sign)
                if matched.setdefault((left,other),record)!=record:raise ValueError("different shard result")
    for (left,other),(state,target,old,n,key,sign) in sorted(matched.items()):
        if state=="U":continue
        outcome={"N":"对照路线关闭","Y":"两路线共同命中"}[state]
        lines.append(f"扩展检索对照 {left} × {other} {cat[other]['name']} {target} 帧{n+1} {key}={sign} {old}→{state} {outcome}")
    return lines

if __name__=="__main__":
    from tempfile import TemporaryDirectory
    from pathlib import Path
    snap=check(sessions())
    sid,s=next((k,v) for k,v in snap if k=="wave1.1")
    with TemporaryDirectory() as tmp:
        assert sum("未加载" in line for line in supplement(sid,s,Path(tmp)))==3
    import itertools
    summary=Counter()
    universe=set(cat)-{"XU113-111","XU113-112"}
    pending={(r["context"][0],r["other"]) for r in read_once(out/"v1-prompts.json")}
    all_states={}
    for i in range(3):
        for row,_,post in read_once(out/f"v1-prefix-{i}.json"):
            for k,(state,_) in post.items():
                if row[0]!=k:
                    assert all_states.setdefault((row[0],k),state)==state
    assert set(all_states)==set(itertools.permutations(universe,2))
    assert pending=={pair for pair,state in all_states.items() if state=="U"}
    for sid,s in snap:
        if not any(r.get("candidate") for r in s["frames"][-1]["results"]):continue
        lines=supplement(sid,s)
        summary.update(closed=sum(t.endswith("对照路线关闭") for t in lines),joint=sum(t.endswith("两路线共同命中") for t in lines),support=sum(" 单删对照" in t for t in lines),directions=sum(t.startswith("转折帧") for t in lines))
    print(summary)
    assert summary==dict(support=130,directions=12163,closed=38,joint=9)
