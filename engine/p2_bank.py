"""Frozen synthetic operator inputs only. The selector never receives this inventory."""
from collections import Counter
from copy import deepcopy
from p2_space import digest

PIN="e6bcc01f0dde0b49d5ddf53a3299cf6a26c704f98b5258b5c57226fd1fa2bc37"

def verify_bank(bank):
    if digest(bank)!=PIN:
        raise ValueError("frozen observation bank changed")

def controls():
    from v1_cohort import INDICES,sessions
    from v1_live import start_args
    bank={}
    for i in INDICES:
        sid,s=sessions[i]
        initial=s["initial"]
        f=initial["frame"]
        card=start_args(["--frame",str(f["at"]),str(f["cutoff"]),*initial["seed"]])
        assert sid not in bank and not initial["records"]
        bank[sid]=card
        for a in s["answers"]:
            if a is None:continue
            assert (a["case"],a["course"])==(f["case"],f["course"])
            assessment=a["assessment"]
            if assessment==f["assessment"]:assessment="now"
            elif assessment=="now":raise ValueError("assessment collision")
            card["records"].append(dict(a,case="synthetic-live",course="course-one",assessment=assessment))
    verify_bank(bank)
    assert len(bank)==128
    verify_bank(dict(reversed(list(bank.items()))))
    duplicates=Counter()
    for card in bank.values():
        rows=card["records"]
        assert len({a["id"] for a in rows})==len(rows)
        for k,n in Counter(a["key"] for a in rows).items():
            if n>1:
                assert len({a["ref"] for a in rows if a["key"]==k})==n
                duplicates[n]+=1
    assert duplicates=={2:3,3:1}
    for variant in ("collapse","ref","time","id","order","session","type"):
        changed=deepcopy(bank)
        records=changed["final23.12"]["records"]
        repeated=[a for a in records if a["key"]=="actual_attacks_for_day_ledger"]
        left,right=repeated[:2]
        if variant=="collapse":records.remove(left)
        elif variant=="ref":left["ref"]=right["ref"]
        elif variant=="id":left["id"]=right["id"]
        elif variant=="time":left["visible"]+=1
        elif variant=="type":left["at"]=float(left["at"])
        elif variant=="session":changed["final23.1"]["records"].append(records.pop())
        elif variant=="order":
            i,j=records.index(left),records.index(right)
            records[i],records[j]=records[j],records[i]
        assert changed!=bank or variant=="type"
        try:verify_bank(changed)
        except ValueError:continue
        raise AssertionError(variant)
    print("128 isolated sessions, 808 observations, four repeated-key groups, seven alterations rejected")
