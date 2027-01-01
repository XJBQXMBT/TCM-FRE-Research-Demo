"""Scope inventory. A slot is not a synonym authorization."""
from collections import Counter
from pathlib import Path
import json

def verify_scope(book):
    # Frozen engineering assignment only. This digest does not grant medical approval.
    from p2_space import digest
    if digest(book)!="438fbe6a5b1f2e1b45f33b2b8fe76503bd02fd495e2978798d883aa02029dee1":
        raise ValueError("condition scope or family changed")
    return book

def distinct_policies(entries):
    rows=dict(entries)
    if len(rows)!=len(entries):raise ValueError("duplicate policy label")
    return rows

def registry():
    from plan_data import e,rs
    families={"43":{q["key"] for r in rs for q in r["slots"]},"15":set(e.old15().KEYS),"55":set()}
    for _,_,module in e.temporal_registrations():
        families["55"].update(module.KEYS)
    rows=json.loads(Path(__file__).with_name("p2_policy.json").read_text(encoding="utf8"),object_pairs_hook=distinct_policies)
    keys=set.union(*families.values())
    if Counter(k for group in rows.values() for k in group)!=Counter(keys):
        raise ValueError("registry drift or duplicate")
    return verify_scope({k:(policy,tuple(sorted(f for f,v in families.items() if k in v)))
            for policy,group in rows.items() for k in group})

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

    assert verify_scope(dict(reversed(list(book.items()))))==book
    for a,b in (("actual_sweat","actual_headache"),("same_dose_feet_warm","actual_sweat")):
        altered=dict(book)
        altered[a],altered[b]=altered[b],altered[a]
        assert Counter(altered.values())==Counter(book.values())
        try:verify_scope(altered)
        except ValueError:pass
        else:raise AssertionError("equal-count swap")
    wrong=dict(book,actual_sweat=(book["actual_sweat"][0],("43",)))
    try:verify_scope(wrong)
    except ValueError:pass
    else:raise AssertionError("lost family")
    try:json.loads('{"a":[],"a":[]}',object_pairs_hook=distinct_policies)
    except ValueError:pass
    else:raise AssertionError("duplicate policy")
    print("scope pin: reorder accepted, two swaps, missing family and duplicate label rejected")
    from p2_bank import controls
    controls()
