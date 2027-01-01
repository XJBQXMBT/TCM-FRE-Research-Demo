"""Local JSONL protocol for a trusted synthetic respondent, never an LLM write channel."""
import json,sys,shutil
from p2_space import prompt,apply
from v1_live import start,e,rs,cat,positive_receipts
from p2_registry import registry

FORM_REQUEST=object()
MAP_REQUEST=object()
WORDS={"Y":("Y","有","是"),"N":("N","无","没有","否"),"U":("U","未记","不清楚","不知道"),"C":("C","冲突")}
NORMAL={word:k for k,words in WORDS.items() for word in words}

def question(ticket):
    return {"question":ticket["question"],"token":ticket["token"]}

def candidate(ticket,proposal,text):
    if not isinstance(proposal,dict) or set(proposal)!={"token","state","version","source","span"}:
        raise ValueError("invalid proposal")
    if (proposal["token"]!=ticket["token"] or type(proposal["state"])!=str or proposal["state"] not in WORDS
        or not all(isinstance(proposal[k],str) and proposal[k].strip() for k in ("version","source"))
        or not isinstance(proposal["span"],list) or len(proposal["span"])!=2
        or not all(type(i)==int for i in proposal["span"]) or not 0<=proposal["span"][0]<proposal["span"][1]<=len(text)):
        raise ValueError("unbound proposal")
    lo,hi=proposal["span"]
    return dict(proposal,span=[lo,hi],raw=text[lo:hi],review="pending",confidence=None)

def respond(card,frame,seen,data):
    if not isinstance(data,dict) or set(data)!={"token","answer"}:raise ValueError("trusted answer required")
    if type(data["answer"])!=str:raise ValueError("invalid answer type")
    sign=NORMAL.get(data["answer"])
    if not sign:raise ValueError("unsupported answer")
    return apply(card,frame,seen,dict(token=data["token"],state=sign))

def session(seeds,ask,*,proposal_only=None,trusted_prefix=(),form_io=None,clock=None):
    """Replay operator answers only. Tokens bind context, never authenticate a user."""
    if type(trusted_prefix)!=tuple or (trusted_prefix and proposal_only is None):
        raise ValueError("prefix requires proposal mode")
    prefix=[]
    for item in trusted_prefix:
        if (type(item)!=dict or set(item)!={"token","answer"} or
            type(item["token"])!=str or type(item["answer"])!=str or item["answer"] not in NORMAL):
            raise ValueError("invalid prefix answer")
        prefix.append(item.copy())
    if proposal_only is not None and (ask is not None or form_io is not None):
        raise ValueError("proposal and answer channels must be separate")
    from p2_cues import vocabulary,inspect_cue
    if not isinstance(seeds,(list,tuple)) or not 1<=len(seeds)<=3:raise ValueError("seed count")
    lookup=vocabulary()
    inspected=[inspect_cue(s,lookup) for s in seeds]
    missed=[i+1 for i,x in enumerate(inspected) if not x["exact"]]
    if missed:
        return dict(stop="unrecognized_cue",unmatched_positions=missed,audit=[],receipts=[])
    words=[x["lookup"] for x in inspected]
    if clock is None:card=start(words)
    else:
        if form_io is None or proposal_only is not None or type(clock)!=tuple or len(clock)!=2 or any(type(n)!=int for n in clock):
            raise ValueError("operator clock only")
        from v1_live import start_args
        card=start_args(["--frame",str(clock[0]),str(clock[1]),*words])
        if clock[0]>clock[1]:raise ValueError("assessment after cutoff")
    book=registry()
    seen=set()
    prior,t=e.old15(),e.temporal_registrations()
    from p2_offer import offered,following
    audit=[]
    deferred=set()
    def scope(key):
        from v1_live import agenda,signature
        return (key,tuple(sorted(signature(r) for _,owners in agenda(frame)
                                 for r in owners if r["next"]["key"]==key)))
    def pending_questions():
        from v1_live import agenda,signature
        from p2_space import digest
        from p2_index import catalogue,gaps,scope_note
        index=catalogue(gaps())
        grouped={}
        for _,owners in agenda(frame):
            for row in owners:
                q=row["next"]
                k=q["key"]
                if scope(k) not in deferred:continue
                qualifiers={field:q[field] for field in ("phase","assessment","binding","value","exact_value","permitted_values") if field in q}
                group=grouped.setdefault((k,signature(row)),dict(key=k,question=q.get("text",k),
                    qualifiers=qualifiers,assessment_frame=card["frame"].copy(),
                    scope=digest([card["frame"],signature(row)]),state="U",owners=[]))
                group["owners"].append(dict(route=row["route"],source=e.source_locator(row["source"]),
                    review=scope_note(index,k,row["route"])))
        return list(grouped.values())
    def stop(reason,frame=None):
        if len(audit)<len(prefix):raise ValueError("unconsumed prefix")
        receipts=positive_receipts(card,frame) if frame is not None and proposal_only is None else []
        result=dict(stop=reason,audit=audit,receipts=receipts)
        if form_io is not None and frame is not None:
            from p2_guided import literature
            result["literature"]=literature(card,frame)
            if reason=="unrecorded":result["pending"]=pending_questions()
        return result
    while True:
        frame,=e.batch([card],rs,cat,shutil.which("lean"),True,True,prior,t)
        if audit and "offered" in audit[-1] and "following" not in audit[-1]:
            step=audit[-1]
            step["following"]=following(card,frame,step["records"][0],step["offered"])
        if any(r["state"] in ("C","X") for r in frame["results"]):
            from v1_live import clarification
            if form_io is None or not clarification(frame):return stop("clarify")
            if len(card["records"])>=120:return stop("limit")
            from v1_form import enter
            try:updated=enter(card,frame,*form_io)
            except EOFError:return stop("clarify")
            except ValueError as exc:
                form_io[1](str(exc))
                return stop("clarify")
            added=updated["records"][len(card["records"]):]
            if len(added)!=1:raise ValueError("clarification cardinality")
            audit.append(dict(channel="clarification",records=added,offered=offered(card,frame,added)))
            card=updated
            continue
        if not any(r.get("next") for r in frame["results"]):
            return stop("complete",frame)
        try:
            ticket,_=prompt(card,frame,seen)
            if form_io is not None:
                if ticket["key"] not in book:raise ValueError("unregistered question")
                if len(card["records"])>=120:return stop("limit")
                data=ask(question(ticket))
                if data is MAP_REQUEST:
                    from p3_map import explore,explain
                    if len(card["records"])>=119:
                        form_io[1]("剩余空间不足以安全预览冲突。")
                        continue
                    preview=explore(card,frame,seen)
                    form_io[1](explain(preview))
                    form_io[1]("仅合成预览，未写入。Y 有、N 无、U 未记、C 冲突。",
                               json.dumps(preview,ensure_ascii=False))
                    continue
                if data is FORM_REQUEST:
                    from p2_space import NeedsStructure
                    raise NeedsStructure("manual record")

        except ValueError as err:
            from p2_space import NeedsStructure
            if form_io is not None and isinstance(err,NeedsStructure):
                from v1_form import enter,options
                if len(card["records"])>=120:return stop("limit")
                while True:
                    keys=options(frame)
                    if not keys:return stop("needs_review")
                    skipped={k for k in keys if scope(k) in deferred}
                    if len(skipped)==len(keys):return stop("unrecorded",frame)
                    unknown=[]
                    try:
                        updated=enter(card,frame,*form_io,exclude=skipped,defer=unknown.append)
                        break
                    except EOFError:return stop("quit")
                    except ValueError as exc:
                        form_io[1](str(exc))
                        if not unknown:return stop("not_submitted")
                        deferred.add(scope(unknown[0]))
                added=updated["records"][len(card["records"]):]
                if len(added)!=1:raise ValueError("form cardinality")
                audit.append(dict(channel="form",records=added,offered=offered(card,frame,added)))
                card=updated
                continue
            return stop(str(err),frame)
        if ticket["key"] not in book:raise ValueError("unregistered question")
        if len(card["records"])>=120:return stop("limit")
        if len(audit)<len(prefix):
            data=prefix[len(audit)]
        elif proposal_only is not None:
            from p2_source import ask_current,review_current,replay_current
            obs,model,generate=proposal_only
            payload=ask_current(card,frame,seen,obs,model)
            archived=json.loads(json.dumps(generate(payload)),object_pairs_hook=e.unique)
            pending=review_current(card,frame,seen,obs,model,archived)
            verified=replay_current(card,frame,seen,obs,model,archived,pending)
            return dict(stop="pending",audit=audit,receipts=[],proposal=verified,
                        archived=archived,question=ticket["question"])
        elif form_io is None:data=ask(question(ticket))
        if data is None:return dict(stop="quit",audit=audit,receipts=[])
        if form_io is not None and NORMAL.get(data["answer"])=="U":
            deferred.add(scope(ticket["key"]))
        n=len(card["records"])
        card,seen,_=respond(card,frame,seen,data)
        audit.append(dict(ticket=ticket,answer=data["answer"],records=card["records"][n:]))

def console(q):
    print(json.dumps(q,ensure_ascii=False),flush=True)
    line=sys.stdin.readline()
    return json.loads(line,object_pairs_hook=e.unique) if line else None

if __name__=="__main__":
    print(json.dumps(session(sys.argv[2:],console),ensure_ascii=False))
