"""Readable rendering of already verified hypothetical bundles, no new inference."""
def direction(role):
    return {"literary_permission_not_clinical":"文献许可（可与）",
            "literary_named_direction_not_clinical":"文献指向"}[role]

def joint_summary(items):
    if not items:return ["暂无经核对的当前表现补证组合。时序分支需另交记录，未据此排除任何路线。"]
    lines=["以下各组独立试算，不合并假设。没有写入本轮记录。"]
    for n,item in enumerate(items,1):
        cert=item["hypothetical_receipt"]
        lines.append(f"假设组 {n} · {item['route']} · §{cert['clause']} · 截止 {cert['cutoff']}")
        lines.append(f"  已有证据支持 {len(item['retained'])} 项，仍须同时补齐以下 {len(item['changes'])} 项")
        for x in item["changes"]:
            sign={"Y":"明确有","N":"明确无"}[x["answer"]]
            limit="" if x["value"] is None else f"  证据限定 {x['value']}"
            lines.append(f"  [{sign}] {x['question']}  ({x['key']}){limit}")
        lines.append(f"  若本组假设成立，该条{direction(item['role'])} {item['candidate']}。逐项删除均回到待补。")
    return lines
