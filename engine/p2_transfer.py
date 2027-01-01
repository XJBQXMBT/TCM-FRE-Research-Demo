"""Offline synthetic form transfer. Never feed a formula or a target route to the solver."""
from collections import Counter
from v1_live import start_args,e,rs,cat,shutil
from v1_cohort import INDICES,sessions
from p2_cues import vocabulary,inspect_cue
from p2_guided import literature
from v1_form_test import replay
from p2_space import prompt,NeedsStructure
from v1_form import options

import copy

book=vocabulary()
cards=[]
jobs=[]
counts=Counter()
for i in INDICES:
    sid,s=sessions[i]
    orig=s["initial"]
    f=orig["frame"]
    assert not orig["records"]
    cues=[inspect_cue(w,book) for w in orig["seed"]]
    assert all(x["exact"] for x in cues)
    card=start_args(["--frame",str(f["at"]),str(f["cutoff"]),*[x["lookup"] for x in cues]])
    pos=len(cards)
    cards.append(card)
    for old in s["answers"]:
        if old is None:continue
        assert old["case"]==f["case"] and old["course"]==f["course"]
        a=dict(old,case="synthetic-live",course="course-one")
        if a["assessment"]==f["assessment"]:a["assessment"]="now"
        elif a["assessment"]=="now":raise ValueError("assessment collision")
        card=dict(card,records=card["records"]+[a])
        cards.append(card)
    jobs.append((sid,pos,len(cards)-1))
from p2_bank import verify_bank
verify_bank({sid:cards[end] for sid,_,end in jobs})
print("hypothetical prefix frames",len(cards),flush=True)
runs=e.batch(copy.deepcopy(cards),rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
assert len(runs)==len(cards)
import sys
if sys.argv[2:]==["--pairs"]:
    from p3_pairs import matrix
    matrix(jobs,cards,runs)
    raise SystemExit(0)
if sys.argv[2:]==["--policy"]:
    from p3_compare import check
    check(jobs,cards,runs)
    from p3_episode import experiment
    experiment(jobs,cards,runs)
    raise SystemExit(0)
if sys.argv[2:]==["--alternatives"] or sys.argv[2:3]==["--pair"]:
    from p3_alternatives import check
    check(cards,runs,jobs)
    raise SystemExit(0)

def coverage():
    """Frozen prefix inventory. A displayed key is not evidence of acceptance."""
    from p2_index import catalogue,gaps
    from p2_space import digest
    book=catalogue(gaps())
    asked=Counter()
    submitted=Counter()
    for sid,pos,end in jobs:
        for i in range(pos,end+1):
            questions={row["next"]["key"] for row in runs[i]["results"] if row.get("next")}
            asked.update(questions)
            if i<end:
                key=cards[i+1]["records"][-1]["key"]
                assert key in questions,(sid,i-pos,key)
                submitted[key]+=1
    aux={"same_dose_feet_warm","same_dose_hands_still_cold","same_assessment_neck_stiffness"}
    assert set(asked)==set(submitted)==set(book)-aux
    assert sum(submitted.values())==808 and len(submitted)==475
    assert digest(sorted(asked))=="9e7eb479d61fa227c838174a6f08c939f556da719c9a58cbf1aab663235d33c5"
    assert all(not row["clinical_alias_authorized"] for row in book.values())
    print("prefix questions and submitted keys",len(asked),len(submitted),"auxiliary",len(aux))
    print("submitted key location status",Counter(book[k]["status"] for k in submitted))
    return set(submitted)
submitted_keys=coverage()

from v1_cohort import DIGEST
import hashlib,json
original=[dict(sessions[i][1]["initial"],records=[a for a in sessions[i][1]["answers"] if a is not None]) for i in INDICES]
ends=e.batch(copy.deepcopy(original),rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
def exits(items,sid):
    return sorted((x["item"],sid,str(x["route"]),x["role"]) for x in items)
reference={sid:literature(c,f) for (sid,_,_),c,f in zip(jobs,original,ends,strict=True)}
expected=sorted(row for sid,items in reference.items() for row in exits(items,sid))
assert hashlib.sha256(json.dumps(expected).encode()).hexdigest()==DIGEST
from p2_protocol import respond,NORMAL
from v1_live import reply,signature
from p2_space import digest as digest_field
# Pin the operator vocabulary independently of the runtime lookup. No clinical synonym grant.
operator_words={"Y":"Y 有 是","N":"N 无 没有 否","U":"U 未记 不清楚 不知道","C":"C 冲突"}
assert NORMAL=={word:state for state,terms in operator_words.items() for word in terms.split()}
word_checks=Counter()
manual_keys=set()
answer_alignment=Counter()
def check_operator(card,frame,ticket,owner):
    manual_keys.add(ticket["key"])
    for state,terms in operator_words.items():
        expected=reply(card,owner,state)
        for word in terms.split():
            updated,seen,proof=respond(card,frame,set(),dict(token=ticket["token"],answer=word))
            assert updated==expected and proof==ticket and seen=={signature(owner)}
            assert (updated==card)==(state=="U")
            word_checks[state]+=1

rows=[]
pending=[]
blocked=[]
for sid,pos,end in jobs:
    card=cards[pos]
    for j in range(pos,end+1):
        frame=runs[j]
        if any(r["state"] in ("C","X") for r in frame["results"]):
            counts["clarify"]+=1
            blocked.append((sid,j-pos))
            break
        if j==end:
            shown=literature(card,frame)
            assert sorted(shown,key=str)==sorted(reference[sid],key=str)
            if any(r.get("next") for r in frame["results"]):
                assert options(frame)
                pending.extend(exits(shown,sid))
                counts["still open"]+=1
                continue
            assert shown
            rows.extend((x["item"],sid,x["route"],x["role"]) for x in shown)
            counts["complete"]+=1
            continue
        a=cards[j+1]["records"][-1]
        try:t,owner=prompt(card,frame,set())
        except NeedsStructure:channel="form"
        else:
            channel="manual"
            check_operator(card,frame,t,owner)
            # A simple question being available does not mean that the archived
            # respondent answered it. Never substitute even a same-key record.
            if a["key"]!=t["key"]:
                answer_alignment["different_question"]+=1
            else:
                hypothetical=reply(card,owner,a["state"])["records"][-1]
                assert set(hypothetical)==set(a)
                changed={k for k in a if k!="id" and digest_field(a[k])!=digest_field(hypothetical[k])}
                assert changed in (set(),{"visible"}),changed
                answer_alignment["different_visibility" if changed else "same_except_id"]+=1
        assert a["key"] in options(frame)
        card=replay(card,frame,a)
        assert card==cards[j+1]
        counts[channel]+=1
print("offered simple vs archived form",answer_alignment)
assert answer_alignment==dict(different_question=125,different_visibility=167,same_except_id=12)
print("controlled operator answers",word_checks,"keys",len(manual_keys))
assert word_checks==dict(Y=912,N=1216,U=1216,C=608)
print("replayed prefix",counts,"outputs",len(rows),"items",len({x[0] for x in rows}))

# Separate public control. Derive the alternate question from a real unknown answer.
from p2_space import digest
assert digest(sorted(manual_keys))=="beda810c86092f5201be07cf11ed84a63bcf7c24f8a8ec00f7a4847fa4801306"
def deferred_control():
    _,pos,end=next(job for job in jobs if job[0]=="wave2.5")
    assert pos+1<end
    card=cards[pos+1]
    before=copy.deepcopy(card)
    frame=runs[pos+1]
    first,_=prompt(card,frame,set())
    assert first["key"]=="epigastric_pi_soft_on_exam"
    after,seen,_=respond(card,frame,set(),dict(token=first["token"],answer="未记"))
    assert after==before==card
    second,owner=prompt(after,frame,seen)
    assert second["key"]=="chills_at_selected_review" and second["key"] not in manual_keys
    assert second["token"]!=first["token"]
    try:respond(after,frame,seen,dict(token=first["token"],answer="有"))
    except ValueError:pass
    else:raise AssertionError("stale answer transferred to another question")
    for state,terms in operator_words.items():
        for word in terms.split():
            updated,seen2,audit=respond(after,frame,seen,dict(token=second["token"],answer=word))
            assert audit==second and seen2==seen|{signature(owner)}
            assert updated==reply(before,owner,state)
            assert all(x["key"]==second["key"] for x in updated["records"][len(before["records"]):])
    assert manual_keys|{second["key"]} <= submitted_keys
    assert digest(sorted(manual_keys|{second["key"]}))=="c2c30927533928be8dffb96cd682c0fd235f8f8d3b5511b0feb0b82a06f83eff"
    print("separate unknown continuation: 13 answers, stale answer refused, 125-key union")
deferred_control()

assert blocked==[("prior15.14",4)]
assert counts==dict(form=503,manual=304,complete=73,**{"still open":54,"clarify":1})
assert sorted(rows+pending+exits(reference[blocked[0][0]],blocked[0][0]))==expected
print("pending literary rows (not terminal)",len(pending),"blocked",blocked,"terminal roles",Counter(x[3] for x in rows))
from p2_operator_replay import verify
verify(jobs,cards,runs,reference)
from p3_questions import baseline
baseline(cards,runs)
