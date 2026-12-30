"""Pinned synthetic replay. Certificates cover the declared adapter only."""
from plan_data import D,e,out,rules,json,Path,sys
from replay_root import check
import tempfile,os,subprocess,shutil
from copy import deepcopy

def issue(packets):
    base=Path(__file__).resolve().parent
    lean=os.getenv("TCM_LEAN") or shutil.which("lean")
    with tempfile.TemporaryDirectory() as folder:
        from v1_build import build
        tmp=Path(folder)
        build(D,tmp,lean)
        def run(*args,src=None):
            p=subprocess.run([lean,"-DwarningAsError=true",*args],cwd=base,input=src,env=dict(os.environ,LEAN_PATH=folder,V1_FOLDER=folder),capture_output=True,encoding="utf8")
            if p.returncode:raise RuntimeError((p.stdout+p.stderr)[:500])
        run("-o",str(tmp/"ScopeProof.olean"),"ScopeProof.lean")
        (tmp/"packets").write_text("".join(json.dumps(p,ensure_ascii=False)+"\n" for p in packets),encoding="utf8")
        src=(base/"V1Receipt.lean").read_text("utf8")+"""
#eval show IO Unit from do
  let some root ← IO.getEnv "V1_FOLDER" | throw (IO.userError "no folder")
  let f ← IO.FS.Handle.mk (root ++ "/issued") .write
  for line in ← IO.FS.lines (root ++ "/packets") do
    let .ok p := parseStrict line >>= fromJson? (α := Packet) | throw (IO.userError "invalid packet")
    let some j := V1Receipt.wire p | throw (IO.userError "not issued")
    f.putStrLn j.compress
"""
        run("--stdin",src=src)
        return [json.loads(line,object_pairs_hook=e.unique) for line in (tmp/"issued").read_text("utf8").splitlines()]

def verify(rule,packet,trace,archived,cert):
    if len(packet["rules"])!=1:raise ValueError("single rule only")
    r=packet["rules"][0]
    if any(type(cert.get(k)) is not int or cert[k]<0 for k in ("clause","cutoff")):
        raise ValueError("header")
    if (cert["rule"],cert["clause"],cert["cutoff"])!=(r["id"],r["clause"],packet["scope"]["cutoff"]):
        raise ValueError("header")
    fresh=e.evaluate_reply(rule,packet,trace,cert["reply"],True)
    if fresh["state"]!="Y":fresh["source"]=e.source_locator(fresh["source"])
    compared=fresh
    if "slots" not in archived and "source_trace" not in archived and archived["state"]=="U":
        compared={k:v for k,v in fresh.items() if k not in ("slots","source_trace")}
    if e.canonical(compared)!=e.canonical(archived):raise ValueError((archived["route"],[k for k in set(fresh)|set(archived) if fresh.get(k)!=archived.get(k)]))
    return fresh

def replay(snapshot,selected=None):
    jobs=[]
    for sid,s in snapshot:
        if selected and sid!=selected:continue
        records=s["initial"]["records"]+[f["answer"] for f in s["frames"] if f.get("answer")]
        for r in s["frames"][-1]["results"]:
            if not r["route"].startswith("bulk-"):continue
            rule=rules[r["catalogue"]]
            packet,trace=e.declared(rule,dict(s["initial"],records=records))
            jobs.append((sid,rule,packet,trace,r))
    if not jobs:return []
    results=[]
    for job,cert in zip(jobs,issue([j[2] for j in jobs]),strict=True):
        sid,rule,p,t,a=job
        fresh=verify(rule,p,t,a,cert)
        cert["archive_depth"]="完整" if "slots" in a else "仅摘要"
        if selected is None and a["state"]=="Y":
            for field in ("route","candidate","source","slots","source_trace","rule_sha256"):
                tampered=deepcopy(a)
                tampered[field]=None
                try:verify(rule,p,t,tampered,cert)
                except ValueError:pass
                else:raise AssertionError(field)
            try:verify(rule,p,t,a,dict(cert,cutoff=cert["cutoff"]+1))
            except ValueError:pass
            else:raise AssertionError("cutoff")
        results.append((sid,fresh,cert))
    return results

if __name__=="__main__":
    from trace_console import sessions
    values=replay(check(sessions()))
    from collections import Counter
    counts=Counter((r["state"],c["archive_depth"]) for _,r,c in values)
    assert len(values)==395 and counts["Y","完整"]==46 and counts["U","仅摘要"]==88
    print(counts)
    (out/"v1-receipts.log").write_text(str(counts),encoding="utf8")
