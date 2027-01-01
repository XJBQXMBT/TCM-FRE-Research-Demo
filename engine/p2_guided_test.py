"""Trusted console regression with synthetic operator keystrokes."""
from p2_guided import guided
from p2_protocol import session

def run(answers):
    stream=iter(answers)
    def read(_):
        try:return next(stream)
        except StopIteration:raise EOFError
    return guided(["久利"],read,lambda *_:None)

early=["1","Y","first","","90","90","event-a","","OK"]
current=["1","Y","second","@","100","100","event-a","longstanding_and_currently_present","OK"]
ok=run(early+current)
assert len(ok["audit"])==2 and not ok["receipts"]
item,=ok["literature"]
assert item["item"]=="XU113-108" and item["source"]["clause"]==338 and not item["formal"]
for answers,reason in [(["/"],"not_submitted"),(["1","U"],"unrecorded"),([],"quit")]:
    out=run(answers)
    assert out["stop"]==reason and not out["audit"] and not out["receipts"]
bad=current.copy()
bad[6]="event-b"
wrong=run(early+bad)
assert not wrong.get("literature") and not wrong["receipts"]
from v1_live import start,e,rs,cat,shutil
def final_state(audit):
    card=start(["久利"])
    card["records"]=[x for a in audit for x in a["records"]]
    return card
frames=e.batch([final_state(y["audit"]) for y in (ok,wrong)],rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
assert len(wrong["audit"])==2
pair=[next(x for x in f["results"] if x["route"]==item["route"]) for f in frames]
assert pair[0]["state"]=="Y" and pair[1]["state"]=="U" and pair[1]["next"] and not pair[1].get("candidate")
print("other event U, asks",pair[1]["next"]["key"])
try:session(["久利"],None,proposal_only=(None,None,None),form_io=(input,print))
except ValueError as err:assert "separate" in str(err)
else:raise AssertionError("channels mixed")
print("synthetic guided form: one exit, cancellation, unknown, EOF, wrong event and model isolation")

def unknown_only(words):
    questions=[]
    def read(label):
        questions.append(label)
        if len(questions)>6:raise AssertionError("repeated unknown")
        if "选问题" in label:return "1"
        return "U"
    result=guided(words,read,lambda *_:None)
    assert result["stop"]=="unrecorded" and not result["receipts"] and not result.get("literature")
    assert all(not a["records"] for a in result["audit"])
    return questions
assert len(unknown_only(["项背强"]))==1
assert len(unknown_only(["久利"]))==2
print("unknown preserved; no repeat across answer channels")

from p2_mixed_test import mixed
mixed()

def manual(visible):
    answers=iter(["/form","1","Y","source-one","@","100",visible,"","","OK","/"])
    return guided(["项背强"],lambda _:next(answers),lambda *_:None)
entered=manual("100")
assert entered["stop"]=="quit"
step,=entered["audit"]
record,=step["records"]
assert step["channel"]=="form" and record["id"]=="source-one"
assert record["visible"]==100 and record["key"]=="taiyang_context"
late=manual("101")
assert late["stop"]=="not_submitted" and not late["audit"] and not late["receipts"]
print("manual record retained; after-cutoff record refused")

# Public Linux replay already exercises this operator entry. Include its read-only map command.
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name("p3_map_test.py")),run_name="__main__")
