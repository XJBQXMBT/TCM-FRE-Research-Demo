"""Field-by-field synthetic input. The existing admission guard remains authoritative."""
import json

def options(frame):
    from v1_live import agenda,clarification
    q=clarification(frame)
    return sorted({q["key"]} if q else {r["next"]["key"] for _,rs in agenda(frame) for r in rs})

def enter(card,frame,read=input,show=print):
    from v1_live import template,admit_step
    keys=options(frame)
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
    if sign=="U":raise ValueError("未记，仍待补，未写入")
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
    ref=ask("引用编号，无引用留空") or None
    value=ask("限定值，无则留空，整数用 # 前缀")
    value=int(value[1:]) if value.startswith("#") else value or None
    record=dict(info["record"],id=rid,state=sign,assessment=f["assessment"] if assessment=="@" else assessment,
                at=at,visible=visible,ref=ref,value=value)
    show("请核对",record)
    if ask("输入 OK 提交，其他取消").upper()!="OK":raise ValueError("未确认，未写入")
    return admit_step(card,frame,json.dumps(record))
