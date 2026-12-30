"""Scope inventory. A slot is not a synonym authorization."""
from collections import Counter
from pathlib import Path
import json

def registry():
    from plan_data import e,rs
    families={"43":{q["key"] for r in rs for q in r["slots"]},"15":set(e.old15().KEYS),"55":set()}
    for _,_,module in e.temporal_registrations():
        families["55"].update(module.KEYS)
    rows=json.loads(Path(__file__).with_name("p2_policy.json").read_text(encoding="utf8"))
    keys=set.union(*families.values())
    if Counter(k for group in rows.values() for k in group)!=Counter(keys):
        raise ValueError("registry drift or duplicate")
    return {k:(policy,tuple(sorted(f for f,v in families.items() if k in v)))
            for policy,group in rows.items() for k in group}

if __name__=="__main__":
    book=registry()
    assert len(book)==478
    policies=Counter(x[0] for x in book.values())
    assert policies["adapter local"]==219
    assert book["actual_sweat"][0]=="binding required"
    assert book["actual_headache"][0]=="distinct phases"
    assert book["same_dose_feet_warm"][0].startswith("29:")
    print(len(book),policies)
    print("families",Counter(x[1] for x in book.values()))
