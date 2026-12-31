"""Field-by-field synthetic input. The existing admission guard remains authoritative."""
import json

def options(frame):
    from v1_live import agenda,clarification
    q=clarification(frame)
    return sorted({q["key"]} if q else {r["next"]["key"] for _,rs in agenda(frame) for r in rs})

def enter(card,frame,read=input,show=print,*,exclude=(),defer=None):
    from v1_live import template,admit_step
    keys=[key for key in options(frame) if key not in exclude]
    def ask(label):
        s=read(label+" > ").strip()
        if s=="/":raise ValueError("已取消，未写入")
        return s
    show("仅合成记录。任意步骤输入 / 取消。")
    for i,key in enumerate(keys,1):
        for owner in template(card,frame,key)["routes"]:
            q=owner["question"]
            show(i,key,owner["route"],q.get("text",key))
    n=int(ask("选问题编号"))
    if not 1<=n<=len(keys):raise ValueError("编号越界")
    key=keys[n-1]
    info=template(card,frame,key)
    for owner in info["routes"]:
        q=owner["question"]
        show(owner["route"],{k:v for k,v in q.items() if k not in ("text","key","witness")})
    if info.get("eligible_event_ids"):show("可引用事件",info["eligible_event_ids"])
    sign=ask("Y 有 / N 无 / U 未记").upper()
    if sign=="U":
        if defer is not None:defer(key)
        raise ValueError("未记，仍待补，未写入")
    if sign not in ("Y","N"):raise ValueError("需要 Y、N 或 U")
    f=card["frame"]
    show("本次评估",f["assessment"],"时点",f["at"],"截止",f["cutoff"])
    show("已录编号及引用",[(r["id"],r["key"],r["ref"]) for r in card["records"]])
    rid=ask("合成记录编号（回车自动编号）")
    if not rid:
        used={r["id"] for r in card["records"]}
        rid=next(f"form-{i}" for i in range(len(used)+1) if f"form-{i}" not in used)
    assessment=ask("评估编号，@ 表示本次，空表示无评估绑定")
    at=int(ask("事实时点（整数）"))
    visible=int(ask("记录可用时点（整数）"))
    refs=list(info.get("eligible_event_ids",[]))
    vals=[]
    for owner in info["routes"]:
        q=owner["question"]
        b=q.get("binding") or {}
        from v1_binding import reference
        ref=reference(owner["route"],q)
        if ref:refs.append(ref)
        if owner["route"]=="149" and b.get("purge"):refs.append(b["purge"])
        for v in [q.get("exact_value"),q.get("value"),*(q.get("permitted_values") or [])]:
            if type(v) in (int,str) and v not in vals:vals.append(v)
    refs=sorted(set(refs))
    def choose(prompt,choices):
        for i,v in enumerate(choices,1):show(f":{i}",v)
        x=ask(prompt+"（可输入 :序号，= 前缀按原文）" if choices else prompt)
        if x.startswith("="):return x[1:],True
        if choices and x.startswith(":"):
            n=int(x[1:])
            if not 1<=n<=len(choices):raise ValueError("选择越界")
            return choices[n-1],True
        return x,False
    ref,_=choose("引用编号，无引用留空",refs)
    value,literal=choose("限定值，无则留空，整数用 # 前缀",vals)
    if not literal:value=int(value[1:]) if value.startswith("#") else value or None
    record=dict(info["record"],id=rid,state=sign,assessment=f["assessment"] if assessment=="@" else assessment,
                at=at,visible=visible,ref=ref or None,value=value)
    show("请核对",record)
    if ask("输入 OK 提交，其他取消").upper()!="OK":raise ValueError("未确认，未写入")
    return admit_step(card,frame,json.dumps(record))
