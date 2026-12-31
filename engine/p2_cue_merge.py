"""Batch probes of combined retrieval. No rule facts supplied."""
from collections import defaultdict
from p2_space import digest,prompt,NeedsStructure

def design(book):
    buckets=defaultdict(list)
    for w in sorted(book):buckets[tuple(sorted(book[w]))].append(w)
    groups=list(buckets.values())
    combos=set()
    for i,words in enumerate(groups):
        for j,w in enumerate(words):
            other=groups[(i+1)%len(groups)][0]
            combos.add((w,other))
            combos.add((w,other,w))
            if j:combos.add((words[0],w))
    return sorted(combos|{c[::-1] for c in combos})

def signatures(frame):
    return {(r["route"],digest(r.get("next")),r["state"],r["status"]) for r in frame["results"]}

def audit(book,base,combos,frames):
    found={}
    for combo,f in zip(combos,frames,strict=True):
        expected=set.union(*(signatures(base[w]) for w in combo))
        actual=signatures(f)
        if actual!=expected or len(actual)!=len(f["results"]):
            print("unexpected merge",len(combo),len(actual),len(expected),len(f["results"]))
            raise AssertionError("per-route question drift")
        assert all(r["state"]=="U" and not r.get("candidate") and not r.get("documentary_outlet") for r in f["results"])
        from v1_live import start
        try:t,_=prompt(start(list(combo)),f,set())
        except NeedsStructure:
            from v1_form import options
            from v1_live import template
            card=start(list(combo))
            keys=options(f)
            assert keys,("no structured choice",combo)
            result=[]
            for k in keys:
                owners=template(card,f,k)["routes"]
                assert owners,("orphan",k)
                result.append((k,sorted((o["route"],digest(o["question"])) for o in owners)))
        except ValueError as exc:
            if str(exc)!="同键限定不同，须逐条复核":raise
            result=str(exc)
        else:result=(t["key"],t["question"],digest(t["sources"]))
        key=tuple(sorted(set(combo)))
        assert found.setdefault(key,result)==result
    print("combined",len(combos),"unique sets",len(found),"without fact writes")
