"""Independent evaluation of the frozen declarative grammar, synthetic only."""
from collections import Counter
from v1_cohort import INDICES,sessions
from v1_receipt import e,rules,issue

def truth(expr,values):
    stack=[]
    for op in expr:
        if op.startswith("atom:"):stack.append(values[op[5:]])
        elif op=="not":stack.append(2-stack.pop())
        elif op in ("and","or"):
            a,b=stack.pop(),stack.pop()
            stack.append((min if op=="and" else max)(a,b))
        else:raise ValueError(op)
    result,=stack
    return result

def audit(p,cert):
    scope=p["scope"]
    rule,=p["rules"]
    row,=cert["reply"]["rows"]
    assert cert["cutoff"]==scope["cutoff"] and rule["scopeExpr"]==["top"]
    assert rule["id"]==cert["rule"]==row["id"] and row["source"]==rule["source"]
    assert rule["clause"]==cert["clause"]==row["clause"]
    values={}
    used=[]
    for spec,slot in zip(rule["slots"],row["slots"],strict=True):
        key=spec["id"]
        accepted={"Y":[],"N":[]}
        for x in p["evidence"]:
            if any(x[k]!=scope[k] for k in ("patient","registry","episode","assessment")):continue
            if x["visible"]>scope["cutoff"] or x["at"]>scope["at"]:continue
            if (x["rule"],x["slot"],x["role"],x["time"])!=(rule["id"],key,spec["role"],spec["time"]):continue
            accepted[x["state"]].append(x["id"])
        y,n=accepted["Y"],accepted["N"]
        used.extend(y+n)
        state="C" if y and n else "Y" if y else "N" if n else "U"
        assert slot==dict(key=key,state=state,positiveIds=y,negativeIds=n),key
        assert key not in values
        values[key]="NUYC".index(state)
    expr=rule["guardExpr"]
    expected="C" if 3 in values.values() else "NUY"[truth(expr,values)]
    next_key=None
    if expected=="C":next_key=next(k for k,v in values.items() if v==3)
    if expected=="U":
        next_key=next((k for k,v in values.items() if v==1 and
                       any(truth(expr,dict(values,**{k:z}))!=1 for z in [0,2])),None)
    assert (row["result"],row["next"])==(expected,next_key),(rule["id"],expected,next_key,row["next"])
    assert row["status"]==dict(Y="matched",N="closed",U="ask",C="conflict")[expected]
    assert bool(row["candidate"])==(expected=="Y")
    return expected,used,next_key

tasks=[]
for index in INDICES:
    sid,s=sessions[index]
    answers=[a for a in s["answers"] if a]
    for rule in rules.values():
        if not set(rule["cues"]).intersection(s["initial"]["seed"]):continue
        for depth in range(len(answers)+1):
            card=dict(s["initial"],records=answers[:depth])
            packet,_=e.declared(rule,card)
            tasks.append((sid,rule,packet,depth,answers))
stats=Counter()
controls=[]
matched=[]
prefixes=Counter()
transitions=Counter()
seen=set()
for (sid,rule,p,d,answers),cert in zip(tasks,issue([t[2] for t in tasks]),strict=True):
    state,used,key=audit(p,cert)
    if state=="Y":assert cert["reply"]["rows"][0]["candidate"]==rule["target"]["name"]
    assert set(used)<={a["id"] for a in answers[:d]}
    current=Counter(used)
    if d==0:
        assert not used and state=="U"
    else:
        assert previous<=current
        assert set(current-previous)<={answers[d-1]["id"]}
        if current==previous:assert (state,key)==last
        transitions[last[0]+state]+=1
    previous,last=current,(state,key)
    prefixes[state]+=1
    print("step",sid,rule["id"],d,state,key,used)
    if d!=len(answers):continue
    if state=="Y":
        matched.append((sid,p,set(used)))
        for ev in p["evidence"]:
            if ev["id"] not in used:continue
            opposite=dict(ev,id="counter-"+ev["id"],state={"Y":"N","N":"Y"}[ev["state"]])
            assert opposite["id"] not in used
            rest=[x for x in p["evidence"] if x["id"]!=ev["id"]]
            controls.append(("omit",dict(p,evidence=rest),opposite,cert))
            controls.append(("reverse",dict(p,evidence=rest+[opposite]),opposite,cert))
            for label,change in [("same",{}),("foreign",dict(episode="other-course")),
                                 ("late",dict(visible=p["scope"]["cutoff"]+1))]:
                probe=dict(p,evidence=p["evidence"]+[dict(opposite,**change)])
                controls.append((label,probe,opposite,cert))
    seen.add(rule["id"])
    stats[state]+=1
    stats["links"]+=len(used)
    stats["pending_without_single_change"]+=state=="U" and key is None
    print("consumption",sid,rule["id"],state,key,used)
assert len(seen)==43 and stats==dict(Y=46,N=7,U=53,links=223,pending_without_single_change=0)
print("declared end frames",len(seen),stats)
print("step frames",len(tasks),prefixes,"transitions",transitions)
summary=Counter()
changes=Counter()
directions={}
def required_answers(rule,key):
    # All other slots known and satisfied. Keep both answers for a known-only guard.
    hits=[]
    expr=rule["guardExpr"]
    for i,op in enumerate(expr):
        if op=="atom:"+key:
            hits.append("N" if expr[i+1:i+2]==["not"] else "Y")
    if len(hits)==2:
        assert expr[-5:]==["atom:"+key,"atom:"+key,"not","or","and"]
    else:assert len(hits)==1
    return "".join(hits)
for (label,probe,opposite,original),result in zip(controls,issue([c[1] for c in controls]),strict=True):
    state,used,key=audit(probe,result)
    if label in ("omit","reverse"):
        changes[label,state]+=1
        assert opposite["id"].removeprefix("counter-") not in used
        if label=="omit":
            assert state=="U" and key==opposite["slot"]
            rule,=probe["rules"]
            allowed=required_answers(rule,key)
            index=(rule["id"],key)
            assert directions.setdefault(index,allowed)==allowed
            prior,=[s for s in original["reply"]["rows"][0]["slots"] if s["key"]==key]
            assert prior["state"] in allowed
            print("required",*index,allowed,prior["positiveIds"]+prior["negativeIds"])
        else:
            assert opposite["id"] in used
            allowed=directions[result["rule"],opposite["slot"]]
            assert state==("Y" if opposite["state"] in allowed else "N")
            if state=="Y":
                assert result["clause"]==215
                print("known-only",result["rule"],opposite["id"],opposite["state"])
    elif label=="same":
        assert state=="C" and key==opposite["slot"] and opposite["id"] in used
        assert result["reply"]["rows"][0]["target"] is None
    else:
        assert result==original and opposite["id"] not in used
    summary[label]+=1
assert summary==dict(same=186,foreign=186,late=186,omit=186,reverse=186)
print("controls",summary,changes)
assert len({r for r,k in directions})==43
print("directions",len(directions),Counter(directions.values()))
# Specialize the existing proof to the exact RPN expression of the observed packet.
def expression(rule):
    slots=[s["id"] for s in rule["slots"]]
    assert len(slots)==len(set(slots))
    terms=[]
    for op in rule["guardExpr"]:
        if op.startswith("atom:"):terms.append(f"(.atom {slots.index(op[5:])})")
        elif op=="not":terms.append(f"(.neg {terms.pop()})")
        else:
            assert op in ("and","or")
            b,a=terms.pop(),terms.pop()
            terms.append(f"(.{op} {a} {b})")
    term,=terms
    return slots,term

def check_guard(rule):
    import os,subprocess,tempfile
    from pathlib import Path
    from v1_build import build
    from plan_data import D
    slots,term=expression(rule)
    assert len(slots)==4 and rule["clause"]==215
    index=slots.index("explicit_capacity_to_eat")
    guard=Path(__file__).with_name("P3Known.lean").read_text(encoding="utf-8-sig")
    guard+=f"""
def actual215 : FTIR.Expr := {term}
theorem actual215Known (v : Nat → FTIR.Ev) :
    FTIR.eval actual215 v = .y ↔
    FTIR.eval (.and (.and (.atom {slots.index("yangming_present_context")})
      (.atom {slots.index("observed_delirious_speech")})) (.atom {slots.index("observed_tidal_fever")})) v = .y ∧
    (v {index} = .y ∨ v {index} = .n) := by
  exact P3Known.guarded _ {index} v
#print axioms actual215Known
"""
    guard+="""
open FTIR
theorem bothY (a b : Expr) (v : Nat → Ev) :
    eval (.and a b) v = .y ↔ eval a v = .y ∧ eval b v = .y := by
  change meet (eval a v) (eval b v) = .y ↔ _
  cases eval a v <;> cases eval b v <;> decide
theorem negY (i : Nat) (v : Nat → Ev) :
    eval (.neg (.atom i)) v = .y ↔ v i = .n := by
  change neg (v i) = .y ↔ _
  cases v i <;> decide
theorem atomY (i : Nat) (v : Nat → Ev) :
    eval (.atom i) v = .y ↔ v i = .y := Iff.rfl
theorem eitherY (i : Nat) (v : Nat → Ev) :
    eval (.or (.atom i) (.neg (.atom i))) v = .y ↔ v i = .y ∨ v i = .n :=
  P3Known.known_iff i v
attribute [local simp] bothY negY atomY eitherY and_assoc and_comm and_left_comm
theorem bothN (a b : Expr) (v : Nat → Ev) :
    eval (.and a b) v = .n ↔ eval a v = .n ∨ eval b v = .n := by
  change meet (eval a v) (eval b v) = .n ↔ _
  cases eval a v <;> cases eval b v <;> decide
theorem negN (i : Nat) (v : Nat → Ev) :
    eval (.neg (.atom i)) v = .n ↔ v i = .y := by
  change neg (v i) = .n ↔ _
  cases v i <;> decide
theorem atomN (i : Nat) (v : Nat → Ev) :
    eval (.atom i) v = .n ↔ v i = .n := Iff.rfl
theorem eitherN (i : Nat) (v : Nat → Ev) :
    eval (.or (.atom i) (.neg (.atom i))) v ≠ .n := by
  change join (v i) (neg (v i)) ≠ .n
  cases v i <;> decide
attribute [local simp] bothN negN atomN eitherN or_assoc or_comm or_left_comm
theorem undecided (x : Ev) : x = .u ↔ ¬ x = .n ∧ ¬ x = .y := by
  cases x <;> decide
"""
    unique={p["rules"][0]["id"]:p["rules"][0] for _,_,p,_,_ in tasks}
    assert len(unique)==43
    for n,(rid,r) in enumerate(sorted(unique.items())):
        keys,term=expression(r)
        clauses=[]
        for i,k in enumerate(keys):
            states=directions[rid,k]
            clauses.append("("+" ∨ ".join(f"v {i} = .{s.lower()}" for s in states)+")")
        rhs=" ∧ ".join(clauses)
        failures=" ∨ ".join(f"v {i} = .{'n' if directions[rid,k]=='Y' else 'y'}"
                           for i,k in enumerate(keys) if directions[rid,k]!="YN")
        guard+=f"""
theorem signedGuard{n} (v : Nat → Ev) :
    eval {term} v = .y ↔ {rhs} := by
  simp
#print axioms signedGuard{n}
theorem closedGuard{n} (v : Nat → Ev) :
    eval {term} v = .n ↔ {failures} := by
  simp
#print axioms closedGuard{n}
theorem pendingGuard{n} (v : Nat → Ev) :
    eval {term} v = .u ↔ ¬ ({failures}) ∧ ¬ ({rhs}) := by
  rw [undecided, closedGuard{n}, signedGuard{n}]
#print axioms pendingGuard{n}
"""
        print("proof",n,rid,keys)
    import sys
    sys.stdout.flush()
    with tempfile.TemporaryDirectory() as tmp:
        lean=os.environ["TCM_LEAN"]
        build(D,tmp,lean)
        output=subprocess.run([lean,"-DwarningAsError=true","--stdin"],input=guard,encoding="utf8",
                       cwd=tmp,env=dict(os.environ,LEAN_PATH=tmp),stdout=subprocess.PIPE)
        print(output.stdout)
        output.check_returncode()
        assert "sorryAx" not in output.stdout
        assert all(f"'signedGuard{i}' " in output.stdout for i in range(43))
        assert all(f"'closedGuard{i}' " in output.stdout for i in range(43))
        assert all(f"'pendingGuard{i}' " in output.stdout for i in range(43))

selected=[p["rules"][0] for label,p,ev,_ in controls if label=="reverse" and ev["slot"]=="explicit_capacity_to_eat"]
entry,=selected
check_guard(entry)

# Pair omissions. Each one-answer restoration already occurs in the single deletion ledger.
from itertools import combinations
pairs=[]
assert len(matched)==46
for sid,p,ids in matched:
    for a,b in combinations([x for x in p["evidence"] if x["id"] in ids],2):
        rest=[x for x in p["evidence"] if x["id"] not in (a["id"],b["id"])]
        pairs.append((sid,dict(p,evidence=rest),a,b))
split=Counter()
follow=[]
terminal=[]
def answers_for(x):
    return [x,dict(x,id="counter-"+x["id"],state={"Y":"N","N":"Y"}[x["state"]])]
for (sid,p,a,b),cert in zip(pairs,issue([p for _,p,_,_ in pairs]),strict=True):
    state,used,key=audit(p,cert)
    assert state=="U" and key in (a["slot"],b["slot"])
    assert a["id"] not in used and b["id"] not in used
    assert directions[cert["rule"],key]!="YN"
    first,other=(a,b) if a["slot"]==key else (b,a)
    terminal.append(("first-conflict",dict(p,evidence=p["evidence"]+answers_for(first)),first))
    for sign in "YN":
        record=dict(first,state=sign)
        if sign!=first["state"]:record["id"]="counter-"+first["id"]
        next_packet=dict(p,evidence=p["evidence"]+[record])
        follow.append((sid,next_packet,record,other))
    split["known plus signed" if any(directions[cert["rule"],x["slot"]]=="YN" for x in (a,b)) else "two signed"]+=1
print("double omission",len(pairs),split)
branches=Counter()
for (sid,p,record,other),cert in zip(follow,issue([p for _,p,_,_ in follow]),strict=True):
    state,used,key=audit(p,cert)
    assert record["id"] in used and other["id"] not in used
    assert cert["reply"]["rows"][0]["target"] is None
    allowed=directions[cert["rule"],record["slot"]]
    expected=("U",other["slot"]) if record["state"]==allowed else ("N",None)
    assert (state,key)==expected
    if state=="U":
        # This receipt already covers an unrecorded second answer.
        for answer in answers_for(other):
            terminal.append((answer["state"],dict(p,evidence=p["evidence"]+[answer]),other))
        terminal.append(("second-conflict",dict(p,evidence=p["evidence"]+answers_for(other)),other))
    branches[record["state"],state]+=1
    print("follow",sid,cert["rule"],record["slot"],record["id"],record["state"],state,key)
assert len(pairs)==357 and sum(branches.values())==714
print("follow outcomes",branches)
finish=Counter()
for (label,p,focus),cert in zip(terminal,issue([p for _,p,_ in terminal]),strict=True):
    state,used,key=audit(p,cert)
    row,=cert["reply"]["rows"]
    if label.endswith("conflict"):
        assert (state,key)==("C",focus["slot"]) and row["target"] is None
        assert all(x["id"] in used for x in answers_for(focus))
    else:
        expect="Y" if label in directions[cert["rule"],focus["slot"]] else "N"
        assert (state,key)==(expect,None)
        assert Counter(used)==Counter(x["id"] for x in p["evidence"])
        assert (row["target"] is not None)==(expect=="Y")
    finish[label,state]+=1
    print("finish",cert["rule"],label,state,key,used)
assert len(terminal)==1428
print("terminal outcomes",finish)
