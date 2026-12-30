"""Fresh isolated Lean build from the local frozen source package."""
from pathlib import Path
import hashlib,os,shutil,subprocess
PINS={
"FTIRCore":"db28794a4100d3aac673f44c7806937aa4ec07b679ba70d645908069159a1b02",
"MC01Evidence":"9c6b02c6c1e1222e3f1bd6ffe97170853c83bb403e80fef913d983efea680f93",
"MC01Identity":"8c73d456aa320c3b9245816a7aedd82963a412aabb8654d45afaa27dd71a286d",
"MC01Rule":"e5fa319d1fbcb343074bf5860e1188c9455f973f3aa3e705c563348179922c4d",
"KernelPilot":"214841d5defdce0828dfae5b011bbd9ba8d766f034d661e8b5b087a8a7bd5489"}
def build(root,tmp,lean):
    tmp=Path(tmp)
    if any(tmp.iterdir()):raise ValueError("empty build directory required")
    if "version 4.24.0," not in subprocess.check_output([lean,"--version"],text=True):
        raise ValueError("Lean 4.24.0 required")
    for mod,digest in PINS.items():
        src=(root/"core"/(mod+".lean")).read_bytes()
        if hashlib.sha256(src).hexdigest()!=digest:raise ValueError("source mismatch: "+mod)
        (tmp/(mod+".lean")).write_bytes(src)
    for mod in PINS:
        subprocess.run([lean,"-o",mod+".olean",mod+".lean"],cwd=tmp,
            env=dict(os.environ,LEAN_PATH=str(tmp)),check=True,stdout=subprocess.DEVNULL)
