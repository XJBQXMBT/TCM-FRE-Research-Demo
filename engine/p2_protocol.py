"""Local JSONL protocol for a trusted synthetic respondent, never an LLM write channel."""
import json,sys,shutil
from p2_space import prompt,apply
from v1_live import start,e,rs,cat,positive_receipts
from p2_registry import registry

WORDS={"Y":("Y","有","是"),"N":("N","无","没有","否"),"U":("U","未记","不清楚","不知道"),"C":("C","冲突")}
NORMAL={word:k for k,words in WORDS.items() for word in words}

def question(ticket):
    return {"question":ticket["question"],"token":ticket["token"]}

def candidate(ticket,proposal,text):
    if not isinstance(proposal,dict) or set(proposal)!={"token","state","version","source","span"}:
        raise ValueError("invalid proposal")
    if (proposal["token"]!=ticket["token"] or proposal["state"] not in WORDS
        or not all(isinstance(proposal[k],str) and proposal[k].strip() for k in ("version","source"))
        or not isinstance(proposal["span"],list) or len(proposal["span"])!=2
        or not all(type(i)==int for i in proposal["span"]) or not 0<=proposal["span"][0]<proposal["span"][1]<=len(text)):
        raise ValueError("unbound proposal")
    lo,hi=proposal["span"]
    return dict(proposal,span=[lo,hi],raw=text[lo:hi],review="pending",confidence=None)

def respond(card,frame,seen,data):
    if not isinstance(data,dict) or set(data)!={"token","answer"}:raise ValueError("trusted answer required")
    sign=NORMAL.get(data["answer"])
    if not sign:raise ValueError("unsupported answer")
    return apply(card,frame,seen,dict(token=data["token"],state=sign))

def session(seeds,ask):
    card=start(seeds)
    book=registry()
    seen=set()
    prior,t=e.old15(),e.temporal_registrations()
    audit=[]
    while True:
        frame,=e.batch([card],rs,cat,shutil.which("lean"),True,True,prior,t)
        if any(r["state"] in ("C","X") for r in frame["results"]):
            return dict(stop="clarify",audit=audit,receipts=[])
        if not any(r.get("next") for r in frame["results"]):
            return dict(stop="complete",audit=audit,receipts=positive_receipts(card,frame))
        try:ticket,_=prompt(card,frame,seen)
        except ValueError as err:
            return dict(stop=str(err),audit=audit,receipts=positive_receipts(card,frame))
        if ticket["key"] not in book:raise ValueError("unregistered question")
        if len(card["records"])>=120:return dict(stop="limit",audit=audit,receipts=[])
        data=ask(question(ticket))
        if data is None:return dict(stop="quit",audit=audit,receipts=[])
        n=len(card["records"])
        card,seen,_=respond(card,frame,seen,data)
        audit.append(dict(ticket=ticket,answer=data["answer"],records=card["records"][n:]))

def console(q):
    print(json.dumps(q,ensure_ascii=False),flush=True)
    line=sys.stdin.readline()
    return json.loads(line,object_pairs_hook=e.unique) if line else None

if __name__=="__main__":
    print(json.dumps(session(sys.argv[2:],console),ensure_ascii=False))
