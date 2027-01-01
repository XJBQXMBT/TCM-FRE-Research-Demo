"""Dynamic synthetic-only Q&A. Never infer event bindings from binary answers."""
from agenda import agenda,rs,e,cat,json
from v1_scopes import signature
import shutil

def start(seed):
    if not 1<=len(seed)<=3 or not all(e.safe_seed(s,cat) for s in seed):
        raise ValueError("仅接受一至三个无方名的检索词")
    return dict(mode="synthetic-only",seed=seed,records=[],
                frame=dict(case="synthetic-live",course="course-one",assessment="now",at=100,cutoff=100))

def start_args(args):
    if args[:1]!=["--frame"]:return start(args)
    if len(args)<4:raise ValueError("--frame 评估时点 可见截止 检索词")
    card=start(args[3:])
    card["frame"].update(at=int(args[1]),cutoff=int(args[2]))
    e.validate(card,set(),cat)
    return card

def reply(card,r,answer):
    q=r["next"]
    if not (r["route"].startswith("bulk-") and r["state"]=="U" and
            q.get("phase")=="CURRENT" and q.get("assessment")==card["frame"]["assessment"]
            and "value" in q and not q.get("binding")):
        raise ValueError("需独立绑定记录")
    if answer not in ("Y","N","C","U"):raise ValueError("答复无效")
    if answer=="U":return card
    frame=card["frame"]
    recs=list(card["records"])
    if len(recs)+(2 if answer=="C" else 1)>120:raise ValueError("记录上限")
    # A form may already use a generated name or refer to it as an event.
    reserved={r.get(k) for r in recs for k in ("id","ref") if isinstance(r.get(k),str)}
    n=len(recs)+1
    for sign in ("YN" if answer=="C" else answer):
        while f"live-{n}" in reserved:n+=1
        reserved.add(f"live-{n}")
        recs.append(dict(id=f"live-{n}",key=q["key"],state=sign,
                         value=q["value"],ref=None,visible=frame["at"],
                         **{k:frame[k] for k in ("case","course","assessment","at")}))
    return dict(card,records=recs)

ORDERS={"sweat_precedes_assessment":"actual_sweating_procedure",
        "emesis_precedes_assessment":"actual_emesis_procedure",
        "purgation_precedes_assessment":"actual_purgation_procedure"}

def event_ids(card,key,route=None):
    values={"documented_completed"}
    if key=="purgation_precedes_assessment" and route=="r80_1-bound-study":
        values={"documented_major_pill_purgation"}
    f=card["frame"]
    return sorted(r["id"] for r in card["records"]
                  if r["key"]==ORDERS[key] and r["state"]=="Y" and r["assessment"]==""
                  and r["at"]<f["at"] and r["visible"]<=f["cutoff"]
                  and r["case"]==f["case"] and r["course"]==f["course"]
                  and r["ref"] is None and r["value"] in values)

def template(card,frame,key):
    routes=[dict(route=r["route"],question=r["next"]) for _,owners in agenda(frame)
            for r in owners if r["next"]["key"]==key]
    if not routes:raise ValueError("非当前待补键")
    blank=dict.fromkeys("id assessment at visible value state ref".split())
    blank.update(key=key,case=card["frame"]["case"],course=card["frame"]["course"])
    out=dict(record=blank,routes=routes)
    if key in ORDERS:
        for owner in routes:owner["eligible_event_ids"]=event_ids(card,key,owner["route"])
        out["eligible_event_ids"]=sorted({i for row in routes for i in row["eligible_event_ids"]})
    return out

def structured(card,frame,line):
    record=json.loads(line,object_pairs_hook=e.unique)
    offered=[r for _,owners in agenda(frame) for r in owners]
    pending=[r["next"] for r in offered]
    keys={q["key"] for q in pending}
    if not isinstance(record,dict) or not isinstance(record.get("key"),str) or record["key"] not in keys:
        raise ValueError("只能提交当前待补键")
    updated=dict(card,records=card["records"]+[record])
    e.validate(updated,{r["key"] for r in card["records"]}|keys,cat)
    f=card["frame"]
    if any(record[k]!=f[k] for k in ("case","course")) or record["visible"]>f["cutoff"] or record["at"]>f["at"]:
        raise ValueError("病程或时点不符")
    if record["id"].startswith("live-"):raise ValueError("保留编号")
    choices=[r for r in offered if r["next"]["key"]==record["key"]]
    if record["key"] in ORDERS and (
            record["ref"] not in template(card,frame,record["key"])["eligible_event_ids"] or
            (record["assessment"],record["at"])!=(f["assessment"],f["at"]) or
            record["value"]!="documented_before_selected_assessment"):
        raise ValueError("先后关系须引用同类已完成事件并绑定当前评估")
    def eligible(owner):
        q=owner["next"]
        if owner["route"].startswith("bulk-"):
            return (record["assessment"]==f["assessment"] and record["at"]==f["at"]
                    and record["ref"] is None and e.equiv(record["value"],q["value"]))
        if q.get("exact_value") is not None and not e.equiv(record["value"],q["exact_value"]):return False
        if q.get("permitted_values") is not None and not any(
                e.equiv(record["value"],v) for v in q["permitted_values"]):return False
        from v1_binding import matches
        if not matches(owner["route"],q,record,card,f):return False
        binding=q.get("binding") or {}
        if owner["route"]=="149" and binding.get("purge"):
            return (record["ref"]==binding["purge"] and
                    record["assessment"]==binding["review"]==f["assessment"] and
                    record["at"]==f["at"] and any(
                        a["key"]=="actual_other_purge" and a["state"]=="Y" and
                        a["ref"]==binding["purge"] and a["at"]<f["at"] and
                        a["visible"]<=f["cutoff"] and a["case"]==f["case"] and
                        a["course"]==f["course"] for a in card["records"]))
        ids=binding.get("eligible_event_ids")
        if not ids:return True
        phase=q.get("phase")
        if "prior_event" in binding and phase in ("CURRENT","EVENT_EXTRA","COURSE_CONTEXT"):
            anchors=[r for r in card["records"] if r["key"].startswith("prior_actual_")
                     and r["state"]=="Y" and r["ref"]==binding["prior_event"] and r["ref"] in ids
                     and r["assessment"]!=f["assessment"] and r["at"]<f["at"]
                     and r["visible"]<=f["cutoff"] and all(r[k]==f[k] for k in ("case","course"))]
            if not anchors:return False
        if phase in ("EVENT_EXTRA","COURSE_CONTEXT") and "prior_event" in binding:
            if phase=="EVENT_EXTRA" and (not record["ref"] or record["ref"] in ids):return False
            if phase=="COURSE_CONTEXT" and record["ref"] is not None:return False
            return record["at"]<f["at"] and any(
                r["ref"]==binding["prior_event"] and r["ref"] in ids and r["state"]=="Y"
                and r["assessment"]==record["assessment"]!=f["assessment"] and r["at"]<f["at"]
                for r in anchors)
        if phase!="CURRENT" or "prior_event" not in binding:
            return record["ref"] in ids
        # The review carries the event link. Current observations bind to the review.
        event=binding["prior_event"]
        if event not in ids or record["ref"] is not None:return False
        if (record["assessment"],record["at"])!=(f["assessment"],f["at"]):return False
        return any(r["key"]=="review_linked_to_selected_actual_event" and
                   r["state"]=="Y" and r["ref"]==event and r["visible"]<=f["cutoff"] and
                   all(r[k]==f[k] for k in ("case","course","assessment","at"))
                   for r in card["records"])
    if not any(eligible(owner) for owner in choices):
        if all(o["route"]=="149" for o in choices):
            raise ValueError("须绑定同次下法和复核")
        if all(owner["route"].startswith("bulk-") for owner in choices):
            raise ValueError("当前观察的评估、时点、引用或值与待补槽不符")
        if any(q.get("exact_value") is not None or q.get("permitted_values") is not None for q in (o["next"] for o in choices)):
            raise ValueError("记录值或事件绑定不满足问题限定")
        raise ValueError("引用不在候选事件中")
    for old in card["records"]:
        if all(record[k]==old[k] for k in record if k!="id"):
            raise ValueError("重复记录")
    return updated

def declared_positives(frame):
    rows=[]
    seen=set()
    for r in frame["results"]:
        if not r["route"].startswith("bulk-"):continue
        if r["route"] in seen:raise ValueError("声明路线重复")
        seen.add(r["route"])
        yes=r["state"]=="Y"
        if (bool(r.get("candidate"))!=yes or (r["status"]=="matched")!=yes
                or r.get("documentary_outlet")):
            raise ValueError("声明式出口与状态不符，停止展示")
        if yes:rows.append(r)
    return rows

def positive_receipts(card,frame):
    rows=declared_positives(frame)
    if not rows:return []
    from v1_receipt import rules,issue,verify
    jobs=[]
    for row in rows:
        rule=rules[row["catalogue"]]
        packet,trace=e.declared(rule,card)
        jobs.append((rule,packet,trace,row))
    receipts=[]
    for job,cert in zip(jobs,issue([j[1] for j in jobs]),strict=True):
        fresh=verify(*job,cert)
        receipts.append(dict(route=fresh["route"],source=e.source_locator(fresh["source"]),
                             candidate=fresh["candidate"],role=fresh["role"],rule_sha256=fresh["rule_sha256"],certificate=cert))
    return receipts

def progress(previous,records,unanswered):
    """Mirror V1Live.step before accepting another turn."""
    if records>120 or (previous is not None and not (
            previous[0]<records or (previous[0]==records and unanswered<previous[1]))):
        raise ValueError("交互未推进，停止并检查记录或追问范围")
    return records,unanswered

def grouped_states(frame):
    """Preserve every external outlet, including simultaneous pending rows."""
    groups={}
    for row in frame["results"]:
        groups.setdefault(row["route"],[]).append(row)
    result={}
    for route,rows in groups.items():
        if all(r.get("role")=="documentary_external_not_treatment" for r in rows):
            if any(r.get("candidate") for r in rows):raise ValueError("资料出口出现处方候选")
            entries=[(r["state"],r["status"],r.get("documentary_outlet"),
                      (r.get("next") or {}).get("key"),e.source_locator(r["source"])) for r in rows]
            result[route]=("external",sorted(entries,key=lambda v:json.dumps(v,sort_keys=True)))
        else:
            if len(rows)!=1:raise ValueError("具名路线不唯一")
            r=rows[0]
            result[route]=(r["state"],r["status"],r.get("candidate"),r.get("documentary_outlet"))
    return result

def preview(card,frame,current,prior,temporal):
    """One hypothetical answer, holding all other observations fixed."""
    before=grouped_states(frame)
    answers=["Y","N"]
    cards=[reply(card,current,sign) for sign in answers]
    runs=e.batch(cards,rs,cat,shutil.which("lean"),True,True,prior,temporal)
    report={}
    for sign,run in zip(answers,runs,strict=True):
        after=grouped_states(run)
        if before.keys()!=after.keys():raise ValueError("模拟召回范围改变")
        from v1_readout import direction
        report[sign]={"变化":{},"保持":[],"声明式假设出口":{
            r["route"]:dict(模态=direction(r["role"]),方名=r["candidate"],
                            出处=e.source_locator(r["source"]),截止=card["frame"]["cutoff"])
            for r in run["results"] if r["route"].startswith("bulk-") and r.get("candidate")}}
        for route,old in before.items():
            new=after[route]
            if new==old:report[sign]["保持"].append(route)
            else:report[sign]["变化"][route]=[old,new]
    return report

def still_pending(previous,frame,key):
    """Keep repeated keys visible; one observation may not resolve all owners."""
    remaining=[r for r in frame["results"] if (r.get("next") or {}).get("key")==key]
    if not remaining:return []
    unchanged=previous["results"]==frame["results"]
    owners=sorted({r["route"] for r in remaining})
    return [("记录已收，当前输出未变化" if unchanged else "记录已收，仍有同键问题"),
            key,"待核路线",owners,"请核对当前显示的评估、限定及引用，勿重复登记同一记录"]

def select_current(card,pending,seen):
    current=None
    outstanding=set()
    for _,owners in pending:
        r=owners[0]
        if signature(r) in seen:continue
        try:reply(card,r,"U")
        except ValueError:continue
        outstanding.add(signature(r))
        if current is None:current=r
    return current,outstanding

def clarification(frame):
    rows=[r for r in frame["results"] if r["state"] in ("C","X")]
    if len(rows)==1 and rows[0]["state"]=="X" and rows[0].get("next"):
        return rows[0]["next"]

def admit_step(card,frame,line):
    clarify=clarification(frame)
    if not clarify:
        if any(r["state"] in ("C","X") for r in frame["results"]):
            raise ValueError("先澄清冲突或读法")
        return structured(card,frame,line)
    updated=structured(card,frame,line)
    record=updated["records"][-1]
    if record["key"]!=clarify["key"]:raise ValueError("只能补充当前鉴别事实")
    b=clarify.get("binding") or {}
    if "purge" in b and (record["ref"]!=b["purge"] or
            record["assessment"]!=b["review"] or record["at"]!=card["frame"]["at"]):
        raise ValueError("须绑定同次下法和复核")
    return updated

def live(seed,render,explain):
    card=start_args(seed)
    prior,temporal=e.old15(),e.temporal_registrations()
    seen=set()
    previous=None
    submitted=None
    def stop(reason):
        from trace_console import ending
        print("停止原因",reason,"已登记记录",len(card["records"]))
        for tag,r in zip(ending(frame),frame["results"],strict=True):
            print(tag,(r.get("next") or {}).get("key",""))
    print("仅限合成，检索词不计入证据。可输入当前待补键的完整 JSON 记录。",card["frame"])
    while True:
        frame,=e.batch([card],rs,cat,shutil.which("lean"),True,True,prior,temporal)
        if submitted:
            old,key=submitted
            note=still_pending(old,frame,key)
            if note:print(*note)
            submitted=None
        receipts=positive_receipts(card,frame)
        from v1_adapter_receipt import live_adapters
        adapters=live_adapters(card,frame)
        print(*render(frame),sep="\n")
        for item in adapters:print("适配器重放核对（非整链证明）",json.dumps(item,ensure_ascii=False))
        for item in receipts:print("声明式正向 Lean 回执",json.dumps(item,ensure_ascii=False))
        if any(not r["route"].startswith("bulk-") for r in frame["results"]):
            print("适配器分支仅显示运行结果，无整链证明")
        clarify=clarification(frame)
        if not clarify and any(r["state"] in ("C","X") for r in frame["results"]):
            stop(explain(frame))
            return
        pending=agenda(frame)
        if pending and len(card["records"])>=120:
            return stop("记录达到上限，待补项未裁定")
        if not pending:
            stop(explain(frame))
            return
        if clarify:
            print("读法尚未一致，仅补充鉴别事实",clarify["text"])
            while True:
                try:
                    line=input("F逐项填表 U未记暂停 Q退出 或完整JSON记录 > ").strip()
                    if line.upper() in ("Q","U"):return stop("保留读法分歧，未裁定")
                    if line.upper()=="F":
                        from v1_form import enter
                        updated=enter(card,frame,input)
                    else:updated=admit_step(card,frame,line)
                    card=updated
                    break
                except EOFError:return stop("输入结束，保留分歧")
                except (ValueError,TypeError) as err:print("未采纳",err)
            continue
        current,outstanding=select_current(card,pending,seen)
        previous=progress(previous,len(card["records"]),len(outstanding))
        if current:
            q=current["next"]
            print(q["text"],q["evidence_role"],q["value"])
        print("待补键",sorted({r["next"]["key"] for _,owners in pending for r in owners}))
        while True:
            try:
                line=input(("Y有 N无 U未记 C冲突 W模拟有无 " if current else "")+"F 逐项填表 J 联合补证 B [记录] 模拟适配器 ? 键查看模板 JSON记录 Q退出 > ").strip()
                if line.upper()=="Q":return stop("主动退出")
                if line[:2].upper()=="B ":
                    from v1_trial import trial
                    report=trial(card,frame,json.loads(line[2:],object_pairs_hook=e.unique),prior,temporal)
                    print("合成模拟，未写入。仅比较状态与单删，不是证明或处方。",json.dumps(report,ensure_ascii=False))
                    continue
                if line.upper()=="J":
                    from v1_joint import joint
                    from v1_readout import joint_summary
                    items=joint(card,frame,prior,temporal)
                    print("仅当前声明式条件假设，未写入，非处方。",json.dumps(items,ensure_ascii=False))
                    print(*joint_summary(items),sep="\n")
                    continue
                if current and line.upper()=="W":
                    print("仅假设回答，未写入，非正式回执。比较状态和出口",q["key"],
                          json.dumps(preview(card,frame,current,prior,temporal),ensure_ascii=False))
                    continue
                if line.startswith("?"):
                    print(json.dumps(template(card,frame,line[1:].strip()),ensure_ascii=False))
                    continue
                if line.upper()=="F":
                    from v1_form import enter
                    card=enter(card,frame,input)
                    submitted=frame,card["records"][-1]["key"]
                elif line.startswith("{"):
                    card=admit_step(card,frame,line)
                    submitted=frame,card["records"][-1]["key"]
                elif current:
                    card=reply(card,current,line.upper())
                    if line.upper()!="U":submitted=frame,current["next"]["key"]
                    seen.add(signature(current))
                    if line.upper()=="U":print("未记，保留待补",current["next"]["key"])
                else:raise ValueError("需要完整记录")
                break
            except EOFError:return stop("输入结束")
            except (ValueError,TypeError) as err:print("未采纳",err)
