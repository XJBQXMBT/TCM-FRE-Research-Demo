"""Synthetic-only driver. Keep trusted inventory and evaluation outside model input."""
from dataclasses import dataclass
from p2_protocol import candidate,question,respond
from p2_space import digest

@dataclass(frozen=True)
class Source:
    sid:str
    version:str
    text:str
    def __post_init__(self):
        if not all(isinstance(v,str) and v.strip() for v in (self.sid,self.version,self.text)):
            raise ValueError("invalid source")

def request(ticket,src,model):
    if not isinstance(model,str) or not model.strip():raise ValueError("version")
    context=digest(["p2.1",question(ticket),src.sid,src.version,src.text,model])
    return dict(token=context,question=ticket["question"],text=src.text)

def review(ticket,src,model,response):
    req=request(ticket,src,model)
    if (not isinstance(response,dict) or set(response)!={"token","span","state"}
        or response["token"]!=req["token"] or not isinstance(response["state"],str)):
        raise ValueError("context or schema mismatch")
    raw=candidate(req,dict(response,source=src.sid,version=model),src.text)
    if not raw["raw"].strip():raise ValueError("empty evidence")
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
