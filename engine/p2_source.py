"""Synthetic-only driver. Keep trusted inventory and evaluation outside model input."""
from dataclasses import dataclass
from p2_protocol import candidate,question,respond
from p2_space import digest

def visible_text(value):
    """Require a visible base character. Do not normalize the source or its offsets."""
    import unicodedata
    return isinstance(value,str) and any(
        unicodedata.category(c)[0] in "LNPS" for c in value)

@dataclass(frozen=True)
class Source:
    sid:str
    version:str
    text:str
    def __post_init__(self):
        if not all(visible_text(v) for v in (self.sid,self.version,self.text)):
            raise ValueError("invalid source")

def guard_text(text):
    import re,unicodedata
    from v1_live import e,cat
    if not e.token(text):raise ValueError("single short synthetic fragment required")
    compact="".join(c for c in unicodedata.normalize("NFKC",text)
                    if not c.isspace() and unicodedata.category(c)!="Cf")
    # Filter a second view only. Never send this view to the model or use it for offsets.
    plain="".join(c for c in unicodedata.normalize("NFKD",compact)
                  if not unicodedata.category(c).startswith("M"))
    for checked in {compact,unicodedata.normalize("NFKC",plain)}:
        if (not e.safe_seed(checked,cat) or
        re.search(r"XU113|bulk-|r[0-9]+[_-]|(?:答案|金标|金標|正确选项|正確選項|gold|target|route|formula)[:=]",checked,re.I)):
            raise ValueError("withheld: possible answer or route identifier")

def request(ticket,src,model):
    guard_text(src.text)
    guard_text(ticket["question"])
    if not visible_text(model):raise ValueError("version")
    context=digest(["p2.1",question(ticket),src.sid,src.version,src.text,model])
    return dict(token=context,question=ticket["question"],text=src.text)

def review(ticket,src,model,response):
    req=request(ticket,src,model)
    if (not isinstance(response,dict) or set(response)!={"token","span","state"}
        or response["token"]!=req["token"] or not isinstance(response["state"],str)):
        raise ValueError("context or schema mismatch")
    raw=candidate(req,dict(response,source=src.sid,version=model),src.text)
    if not visible_text(raw["raw"]):raise ValueError("empty evidence")
    return dict(raw,sourceVersion=src.version,sourceDigest=digest(src.text))

if __name__=="__main__":
    from dataclasses import replace
    ticket=dict(token="turn",question="合成观察是否存在？",sources=["private"],key="internal")
    src=Source("synthetic-A","v1","未记")
    model="stub-1"
    req=request(ticket,src,model)
    assert set(req)=={"token","text","question"}
    answer=dict(token=req["token"],state="U",span=[0,2])
    result=review(ticket,src,model,answer)
    answer["span"][1]=1
    assert result["span"]==[0,2] and result["raw"]==src.text
    answer["span"][1]=2
    assert result["raw"]=="未记" and result["review"]=="pending" and result["confidence"] is None
    def reject(fn,*args):
        try:fn(*args)
        except ValueError:return
        raise AssertionError("accepted")
    for bad in [replace(src,sid="B"),replace(src,text="无"),replace(src,version="v2")]:
        reject(review,ticket,bad,model,answer)
    reject(review,ticket,src,"stub-2",answer)
    reject(review,dict(ticket,token="new"),src,model,answer)
    for field in ("source","version","formula","route","review","gold","confidence"):
        reject(review,ticket,src,model,dict(answer,**{field:"override"}))
    for span in ([-1,1],[0,3],[1,1],[False,2]):
        reject(review,ticket,src,model,dict(answer,span=span))
    reject(respond,None,None,None,result)
    reject(respond,None,None,None,answer)
    print("1 pending, 18 rejected, no answer writes")
    for invisible in (" ",chr(0x200b),chr(0xfeff),chr(0x2060),chr(0xfe0f),chr(0x301),chr(0)):
        reject(Source,invisible,"v1","未记")
        reject(Source,"A",invisible,"未记")
        reject(Source,"A","v1",invisible)
        reject(request,ticket,src,invisible)
        marked=replace(src,text="未"+invisible+"记")
        if invisible==chr(0):
            reject(request,ticket,marked,model)
            continue
        req2=request(ticket,marked,model)
        isolated=dict(answer,token=req2["token"],span=[1,2])
        reject(review,ticket,marked,model,isolated)
        accepted=review(ticket,marked,model,dict(isolated,span=[0,3]))
        assert accepted["raw"]==marked.text and accepted["span"]==[0,3]
        assert accepted["review"]=="pending" and accepted["sourceDigest"]==digest(marked.text)
    print("invisible-only fields rejected; original offsets preserved")
    from v1_live import cat
    assert len(cat)==113
    for term in cat.values():
        name=term["name"]
        reject(request,ticket,replace(src,text="合成记录"+name),model)
        reject(request,dict(ticket,question="核对"+" ".join(name)),src,model)
    for text in ("记录 XU113-001","查询 r14_1","金标：A","答案=B","记录桂枝\u200b汤"):
        reject(request,ticket,replace(src,text=text),model)
    for mark in (chr(0xfe0f),chr(0x301),chr(0xe0100)):
        for term in cat.values():
            masked=mark.join(term["name"])
            reject(request,ticket,replace(src,text=masked),model)
            reject(request,dict(ticket,question=masked),src,model)
        reject(request,ticket,replace(src,text="rou"+mark+"te=A"),model)
        marked=replace(src,text="未"+mark+"记")
        req2=request(ticket,marked,model)
        assert req2["text"]==marked.text
        assert review(ticket,marked,model,dict(answer,token=req2["token"],span=[2,3]))["raw"]=="记"
    print("678 marked names and 3 route markers blocked, 3 original spans preserved")
    print("113 names blocked in source and question, 5 control leaks blocked")

@dataclass(frozen=True)
class Observation:
    """Trusted synthetic provenance, not model input. No automatic fact writes."""
    source:Source
    case:str
    course:str
    assessment:str
    at:int
    visible:int
    event:str|None=None
    dose:str|None=None
    site:str|None=None
    degree:str|None=None

    def __post_init__(self):
        if not isinstance(self.source,Source):raise ValueError("invalid source")
        for v in (self.case,self.course,self.assessment):
            if not visible_text(v):raise ValueError("missing identity")
        for v in (self.event,self.dose,self.site,self.degree):
            if v is not None and (not visible_text(v)):raise ValueError("invalid qualifier")
        if type(self.at)!=int or type(self.visible)!=int or not 0<=self.at<=self.visible:
            raise ValueError("invalid time")

def current_ticket(card,frame,seen,obs):
    """Only selected-current observations. No projection from dose or event histories."""
    from p2_space import prompt
    from dataclasses import asdict
    f=card["frame"]
    if (obs.case,obs.course,obs.assessment,obs.at)!=(f["case"],f["course"],f["assessment"],f["at"]):
        raise ValueError("wrong observation scope")
    if obs.visible>f["cutoff"] or obs.event is not None or obs.dose is not None:
        raise ValueError("late or event-bound observation")
    ticket,_=prompt(card,frame,seen)
    scope=asdict(obs)
    del scope["source"]
    return dict(ticket,token=digest(["p2.current",ticket["token"],scope])),scope

def ask_current(card,frame,seen,obs,model):
    t,_=current_ticket(card,frame,seen,obs)
    return request(t,obs.source,model)

def review_current(card,frame,seen,obs,model,response):
    t,scope=current_ticket(card,frame,seen,obs)
    return dict(review(t,obs.source,model,response),scope=scope,condition=t["key"])

def replay_current(card,frame,seen,obs,model,archived_response,display):
    """Compare with an independently retained response. Never approve a fact."""
    expected=review_current(card,frame,seen,obs,model,archived_response)
    if not isinstance(display,dict) or digest(display)!=digest(expected):
        raise ValueError("candidate differs from replay")
    return expected

if __name__=="__main__":
    obs=Observation(src,"case","course","now",1,2)
    for field in ("case","course","assessment","event","dose","site","degree"):
        for bad in (chr(0x200b),chr(0xfeff)," ",[],{},True):
            reject(lambda:replace(obs,**{field:bad}))
    assert replace(obs,site="项",degree="轻").degree=="轻"
    for bad in ([],{},False,0,None):
        reject(respond,None,None,None,dict(token="bad",answer=bad))
        reject(candidate,ticket,dict(answer,token=ticket["token"],state=bad,version="v",source="s"),src.text)
    print("42 invalid observation fields and 10 malformed states rejected")
