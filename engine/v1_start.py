"""Run a synthetic live session from a verified Git archive, no cached traces."""
import os,shutil,subprocess,sys,tempfile
from pathlib import Path

def main(words):
    if not __debug__ or sys.version_info<(3,10):
        raise SystemExit("需要 Python 3.10+ 且不启用 -O")
    seeds=words[3:] if words[:1]==["--frame"] else words[1:] if words[:1] in (["--phenotype"],["--guided"],["--question-map"]) else words
    if words[:2]==["--guided","--frame"]:seeds=words[4:]
    if not 1<=len(seeds)<=3:raise SystemExit("请提供1至3个无方名检索词")
    base=Path(__file__).resolve().parent
    lean=os.getenv("TCM_LEAN") or shutil.which("lean")
    if not lean or not Path(lean).is_file():raise SystemExit("请将 Lean 4.24.0 放入 PATH 或指定 TCM_LEAN 可执行文件绝对路径")
    lean=str(Path(lean).resolve())
    if "version 4.24.0," not in subprocess.check_output([lean,"--version"],text=True):
        raise SystemExit("仅支持 Lean 4.24.0")
    env=dict(os.environ,TCM_LEAN=lean,PATH=str(Path(lean).parent)+os.pathsep+os.environ.get("PATH",""))
    with tempfile.TemporaryDirectory(prefix="tcm-live-") as folder:
        root=Path(folder)/"package"
        def run(script,*args):
            return subprocess.run([sys.executable,"-B","-X","utf8",str(base/script),str(root),*args],
                                  env=env,cwd=base.parent).returncode
        import hashlib, zipfile, io
        raw=(base.parent/"frozen-xu113.zip").read_bytes()
        if hashlib.sha256(raw).hexdigest()!="3b4c850caee812ea99e91e48bc47801f48e41e080f932e85b1f5e8f6dc15953f":
            raise SystemExit("冻结包校验失败")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:z.extractall(root)
        if words[:1]==["--pair"] and len(words)==3:
            return run("p2_transfer.py",*words)
        if words==["--check-pairs"]:
            return run("p2_transfer.py","--pairs")
        if words==["--check-declared"]:
            return run("p4_declared.py")
        if words==["--check-consumption"]:
            return run("p4_consumption.py")
        if words==["--check-policy"]:
            return run("p2_transfer.py","--policy")
        if words==["--check-alternatives"]:
            return run("p2_transfer.py","--alternatives")
        if words==["--check-map"]:
            return run("p3_map_test.py")
        if words[:1]==["--question-map"]:
            return run("p3_map.py",*words[1:])
        if words==["--check-transfer"]:
            return run("p2_transfer.py")
        if words==["--check-clock"]:
            return run("p2_clock_test.py")
        if words==["--check-guided"]:
            return run("p2_guided_test.py")
        if words[:1]==["--guided"]:
            return run("p2_guided.py",*words[1:])
        if words==["--check-cue-replay"]:
            return run("p2_cue_replay.py")
        if words==["--check-cues"] or (len(words)==2 and words[0]=="--inspect-cue"):
            return run("p2_cues.py",*words[1:])
        if words==["--check-index"] or (len(words)==2 and words[0]=="--inspect-key"):
            return run("p2_index.py",*words[1:])
        if words==["--check-phenotypes"]:
            return run("p2_registry.py")
        if words[:1]==["--phenotype"]:
            return run("p2_protocol.py",*seeds)
        if words==["--check-space"]:
            return run("p2_space_test.py")
        if words==["--check-protocol"]:
            return run("p2_protocol_test.py")
        if words==["--check-current"]:
            return run("p2_current_test.py")
        if words==["--check-source"]:
            return run("p2_source.py")
        if words==["--check-aux"]:
            return run("p2_aux_test.py")
        if words==["--check-edges"]:
            return run("p2_edge_test.py")
        if words==["--check-identity"]:
            return run("p2_identity_test.py")
        if words==["--check-review"]:
            return run("v1_review_test.py")
        if words==["--check-history"]:
            return run("v1_history_test.py")
        if words==["--check-binding"]:
            return run("v1_purge_test.py")
        if words==["--check-form"]:
            return run("v1_form_live_test.py")
        if words==["--check-short"]:
            return run("v1_short.py")
        if words==["--check-outlets"]:
            return run("v1_outlets.py")
        if words==["--check-149"]:
            return run("v1_delta149.py")
        if words==["--check-output"]:
            return run("v1_modality_test.py")
        if words==["--proofs"]:
            root.with_name(root.name+"-view").mkdir()
            return run("v1_proofs.py")
        return run("trace_console.py","--live",*words)
if __name__=="__main__":raise SystemExit(main(sys.argv[1:]))
