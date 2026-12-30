"""Exact retrieval only. Matching adapter calls do not imply synonymous facts."""
from collections import defaultdict,Counter
import json,sys
from v1_live import rs,e,cat,start

def vocabulary():
    book=defaultdict(set)
    def register(family,name,words):
        for word in words:book[word].add((family,str(name)))
    for rule in rs:register("43",rule["id"],rule["cues"])
    for name,mode,m in e.temporal_registrations():
        if isinstance(m.CUES,dict):
            for k,words in m.CUES.items():register("55",name+"/"+str(k),words)
        else:register("55",name,m.CUES)
    prior=e.old15()
    earlier=dict(prior.CUES)
    for name,m in prior.external_modules().items():
        if name=="149159":earlier.update(m.CUES)
        elif name in ("029","034","131","104","315","025"):earlier[name]=m.CUES
    for k,words in earlier.items():register("15",k,words)
    return dict(book)

def inspect_cue(text,book):
    if type(text)!=str:raise ValueError("text")
    word=text.strip()
    if not e.safe_seed(word,cat):raise ValueError("仅允许无方名线索")
    targets=book.get(word,set())
    return dict(original=text,lookup=word,exact=bool(targets),
                families=sorted({a for a,b in targets}),selectors=len(targets),
                same_selector_count=sum(v==targets for v in book.values()) if targets else 0,
                facts=[],clinical_alias_authorized=False)

if __name__=="__main__":
    book=vocabulary()
    if len(sys.argv)==3:
        print(json.dumps(inspect_cue(sys.argv[2],book),ensure_ascii=False))
    else:
        from v1_cohort import sessions,INDICES
        groups=Counter(tuple(sorted(v)) for v in book.values())
        assert (len(book),len(groups),sum(v>1 for v in groups.values()),sum(v for v in groups.values() if v>1))==(248,132,56,172)
        assert Counter(len({a for a,b in v}) for v in book.values())=={1:212,2:27,3:9}
        for word in book:
            q=inspect_cue(" "+word+" ",book)
            assert q["exact"] and q["lookup"]==word and not q["facts"] and not q["clinical_alias_authorized"]
        for i in INDICES:
            assert all(inspect_cue(x,book)["exact"] for x in sessions[i][1]["initial"]["seed"])
        assert not inspect_cue("未记录是否有汗",book)["exact"]
        assert book["汗出"]!=book["无汗"]
        print("248 cues, 132 selector sets, 36 multi-family, 128 archived seeds supported, zero fact writes")
