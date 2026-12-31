from collections import Counter
from p2_space import prompt,NeedsStructure
from v1_live import start

def first_step(words,frame):
    try:ticket,_=prompt(start(list(words)),frame,set())
    except NeedsStructure:return "structured"
    except ValueError as exc:
        if str(exc)=="同键限定不同，须逐条复核":return "scope"
        raise
    return "question"

def report(book,base):
    items={w:first_step((w,),f) for w,f in base.items()}
    print("first",Counter(items.values()))
    print("families",Counter((len({a for a,b in book[w]}),v) for w,v in items.items()))
    print("stops",Counter((r["next"] or {}).get("phase") for w,f in base.items() if items[w]!="question" for r in f["results"]))
    from v1_form import options
    from v1_live import template
    counts=Counter()
    for word,frame in base.items():
        if items[word]=="question":continue
        card=start([word])
        keys=options(frame)
        for key in keys:
            assert template(card,frame,key)["routes"]
        counts["has_form" if keys else "no_form"]+=1
    print("structured",counts)
    assert Counter(items.values())==dict(question=82,structured=166)
    assert counts==dict(has_form=166),counts
