"""Finite deletion audit over one fixed witness. No monotonicity premise."""
import subprocess,shutil,os
from collections import Counter

def complete(cards,base,records):
    assert len(records)==5
    indices=[]
    for mask in range(32):
        sub=dict(base,records=[r for i,r in enumerate(records) if mask & (1<<i)])
        if sub not in cards:cards.append(sub)
        indices.append(cards.index(sub))
    assert len(set(indices))==32
    return indices

def certify(indices,rows):
    sample=[rows[i] for i in indices]
    states=[r["state"] for r in sample]
    print("mask 0..31, bit 0 = first record", "".join(states),Counter(states),flush=True)
    from agenda import e
    assert sample[-1]["source"]["quote"] and sample[-1]["source"]["clause"]==149
    for i,r in enumerate(sample):
        assert e.source_locator(r["source"])==e.source_locator(sample[-1]["source"]) and r["route"]=="149"
        assert r["state"] in ("U","X","Y") and r["candidate"]==("半夏泻心汤" if i==31 else None)
    # Distinguish a split between two source readings from contradictory facts.
    for mask,pair in ((31,"YY"),(15,"YU"),(23,"UU")):
        row=sample[mask]
        alt,=row["source_trace"]
        raw=alt["original"]
        readings=raw["readings"]
        actual=readings["full_and_no_pain"]+readings["also_explicit_no_hardness"]
        print(mask,raw["states"],actual,row["state"],flush=True)
        assert actual==pair and "C" not in raw["states"].values()
        if mask==15:
            assert row["next"]["key"]=="post_purge_epigastric_hard"
            assert raw["states"]["no_hardness"]=="U"
    codes={"U":0,"X":1,"Y":2}
    table=[codes[s] for s in states]
    # The kernel checks the exact exported table, not Python or the evaluator.
    src=f"""def outcome : List Nat := {table}
theorem onlyFull : ∀ i : Fin 32, outcome[i.val]? = some 2 ↔ i.val = 31 := by decide
theorem removal : outcome[15]? = some 1 ∧
    (∀ i : Fin 4, outcome[31 - 2^i.val]? = some 0) := by decide
-- For this table every strict subset loses the candidate. One is divergent.
theorem strictGap : (∀ i : Fin 31, outcome[i.val]? ≠ some 2) ∧
    ¬ (∀ i : Fin 5, outcome[31 - 2^i.val]? = some 0) := by decide
#print axioms strictGap
#print axioms onlyFull
#print axioms removal
"""
    p=subprocess.run([os.getenv("TCM_LEAN") or shutil.which("lean"),"-DwarningAsError=true","--stdin"],
                     input=src,text=True,encoding="utf8",stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(p.stdout,flush=True)
    p.check_returncode()
    assert "sorryAx" not in p.stdout
