"""Synthetic human operator interface; never accepts a model callback."""
import sys,json
from p2_protocol import session,NORMAL,FORM_REQUEST,MAP_REQUEST

def literature(card,frame):
    from v1_anchor import inspect
    from v1_live import cat,e
    result=[]
    for row in frame["results"]:
        name=row.get("candidate") or row.get("documentary_outlet")
        if not name:continue
        key,=[k for k,item in cat.items() if item["name"]==name]
        src=row["source"]
        loc=src if isinstance(src,str) else str(src.get("clause") or src.get("location"))
        role=inspect(cat,key,dict(initial=card,frames=[frame]),str(row["route"]),loc)
        if role not in ("named","external"):raise ValueError("unverified literary anchor: "+role)
        result.append(dict(item=key,name=name,role=role,route=row["route"],
                           source=e.source_locator(src),formal=False))
    return result

def guided(words,read=input,show=print,*,clock=None):
    def ask(q):
        show(q["question"])
        while True:
            try:a=read("有 / 无 / 未记 / 冲突，/map 预览，/form 录入已有记录，输入 / 结束 > ").strip()
            except EOFError:return None
            if a=="/":return None
            if a=="/map":return MAP_REQUEST
            if a=="/form":return FORM_REQUEST
            if a in NORMAL:return dict(token=q["token"],answer=a)
            show("请按提示作答")
    return session(words,ask,form_io=(read,show),clock=clock)

if __name__=="__main__":
    print("合成研究问答，请勿输入患者信息。结构化记录须人工核对。")
    args=sys.argv[2:]
    clock=None
    if args[:1]==["--frame"]:
        clock=tuple(map(int,args[1:3]))
        args=args[3:]
    print(json.dumps(guided(args,clock=clock),ensure_ascii=False))
