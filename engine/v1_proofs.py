"""M7 replay local proof inventory against the prepared frozen Lean modules."""
from pathlib import Path
import os,sys,subprocess,tempfile,shutil
base=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
out=root.with_name(root.name+"-view")
lean=os.getenv("TCM_LEAN") or shutil.which("lean")
obligations=[
 ("健全","V1Candidate.exactCode","仅候选字段，不含前端"),
 ("限定完备","ScopeProof.packetPosition","成功包逐位输出，不保证召回"),
 ("未知","ScopeProof.nonPositive","求值成功且非肯定"),
 ("冲突","ScopeProof.packetConflict","内核槽冲突"),
 ("排除","FTIR.closed_stays_closed","限未知补全"),
 ("范围","ScopeProof.late","晚于截止"),
 ("来源","ScopeProof.positionWitness","包内位置和证据，未认证外部来源"),
 ("补证健全","FTIR.confirmed_fill","确认器加一致扩展，非生成器证明"),
 ("补证最小","FTIR.required_slots","固定表达式同值子补全，非最小基数"),
 ("追问相关","V1Questions.relevant","限内核单槽"),
 ("终止","V1Queue.replayBound","有限帧展示有界，动态守卫另见下文"),
 ("证书对应","V1Receipt.bound","Lean回执，未证Python渲染")]
mods=["ScopeProof","Fill","V1Questions","V1Candidate","V1Support","V1Queue","V1Receipt","V1WireCandidate","V1Live"]
with tempfile.TemporaryDirectory() as tmp:
    from v1_build import build
    build(root,tmp,lean)
    out.mkdir(exist_ok=True)
    env=dict(os.environ,LEAN_PATH=tmp)
    def run(*args,data=None):
        p=subprocess.run([lean,*args],env=env,cwd=base,input=data,capture_output=True,encoding="utf8")
        if p.returncode:raise RuntimeError(p.stdout+p.stderr)
        return p.stdout
    version=run("--version")
    assert "version 4.24.0," in version
    for mod in mods:
        run("-DwarningAsError=true","-o",str(Path(tmp)/(mod+".olean")),mod+".lean")
    print(run("-DwarningAsError=true","P2Polarity.lean"))
    proof=run("-DwarningAsError=true","P3Known.lean")
    assert "sorryAx" not in proof and all("P3Known."+name in proof for name in ("known_iff","missing","guarded"))
    print(proof)
    text="".join("import "+m+"\n" for m in mods)
    text+="".join(f"#check {n}\n#print axioms {n}\n" for _,n,_ in obligations if n)
    text+="#check V1Live.finiteProgress\n#print axioms V1Live.finiteProgress\n"
    text+="#check V1Receipt.issueIff\n#print axioms V1Receipt.issueIff\n"
    text+="#check V1Receipt.wireBound\n#print axioms V1Receipt.wireBound\n"
    text+="#check V1Receipt.wireCandidate\n#print axioms V1Receipt.wireCandidate\n"
    log=run("-DwarningAsError=true","--stdin",data=text)
    assert "sorryAx" not in log
    lines=["# M7 证明范围","仅列局部证据，不表示整项通过。",version,"|义务|局部定理|限制|依赖|","|---|---|---|---|"]
    for label,n,limit in obligations:
        dep=next(x for x in log.splitlines() if x.startswith("'"+n+"'")) if n else "待证"
        lines.append(f"|{label}|{n or '未绑定'}|{limit}|{dep}|")
    live=next(x for x in log.splitlines() if x.startswith(chr(39)+"V1Live.finiteProgress"+chr(39)))
    lines.extend(["","动态终止补充（同一义务）","满足 V1Live.step 的有效轮次不可能无限延续。未涵盖等待、模板、无效重试或 Python 等价性。",live])
    receipt=next(x for x in log.splitlines() if x.startswith(chr(39)+"V1Receipt.issueIff"+chr(39)))
    lines.extend(["","回执限定完备补充（同一义务）","包执行成功且索引有效，当且仅当该位置有唯一回执。未证明外部事实真实性、召回或前端等价。",receipt])
    wire=next(x for x in log.splitlines() if x.startswith(chr(39)+"V1Receipt.wireBound"+chr(39)))
    lines.extend(["","单规则实际 JSON 对象（不含字节序列化、Python 解码与展示）",wire])
    wc=next(x for x in log.splitlines() if x.startswith(chr(39)+"V1Receipt.wireCandidate"+chr(39)))

    lines.extend(["","单规则 JSON 具名候选须有明确肯定与许可或处方模态",wc])


    (out/"v1-m7.log").write_text(log,encoding="utf8")
    from v1_version import check_manifest
    check_manifest((base/"V1_PROOFS.md").read_text(encoding="utf8"),"\n".join(lines)+"\n")
    print("\n".join(lines))
    print(len(obligations),sum(bool(n) for _,n,_ in obligations))
