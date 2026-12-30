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
    codes={"U":0,"X":1,"Y":2}
    table=[codes[s] for s in states]
    # The kernel checks the exact exported table, not Python or the evaluator.
    src=f"""def outcome : List Nat := {table}
theorem onlyFull : ∀ i : Fin 32, outcome[i.val]? = some 2 ↔ i.val = 31 := by decide
theorem removal : outcome[15]? = some 1 ∧
    (∀ i : Fin 4, outcome[31 - 2^i.val]? = some 0) := by decide
#print axioms onlyFull
#print axioms removal
"""
    p=subprocess.run([os.getenv("TCM_LEAN") or shutil.which("lean"),"-DwarningAsError=true","--stdin"],
                     input=src,text=True,encoding="utf8",stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(p.stdout,flush=True)
    p.check_returncode()
    assert "sorryAx" not in p.stdout
