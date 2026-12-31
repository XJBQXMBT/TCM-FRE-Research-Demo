"""Local prompt comparison against frozen steps, without feeding targets."""
from collections import Counter
from p2_space import prompt,NeedsStructure,apply
from v1_form import options
from v1_live import start

def alignment(jobs,cards,runs):
    steps,paths,fields=Counter(),Counter(),Counter()
    for sid,pos,answers in jobs:
        seen=set()
        initial=cards[pos]
        if initial!=start(initial["seed"]):fields["nondefault initial"]+=1
        reason="aligned"
        for i,a in enumerate(answers):
            c,f=cards[pos+i],runs[pos+i]
            try:t,_=prompt(c,f,seen)
            except NeedsStructure:
                assert a["key"] in options(f)
                outcome="form"
            except ValueError as err:
                if str(err)!="先澄清冲突或分歧":raise
                outcome="clarify"
            else:
                if t["key"]!=a["key"]:outcome="order"
                else:
                    new,seen,_=apply(c,f,seen,dict(token=t["token"],state=a["state"]))
                    added=new["records"][len(c["records"]):]
                    assert len(added)==1
                    diffs={k for k in a.keys()|added[0].keys() if a.get(k)!=added[0].get(k)}
                    fields.update(diffs)
                    outcome="changed" if diffs else "simple"
            steps[outcome]+=1
            if reason=="aligned" and outcome in ("order","changed","clarify"):reason=outcome
        paths[reason]+=1
    print("guided local steps",steps,"field differences",fields,"first discrepancy",paths,flush=True)
    assert sum(steps.values())==808 and sum(paths.values())==128
