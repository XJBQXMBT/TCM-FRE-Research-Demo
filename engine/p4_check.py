"""Public table/Lean consistency. Optional local comparison to frozen references."""
import sys,subprocess
from pathlib import Path

root=Path(__file__).resolve().parent
def check(local):
    rows=[s.split("|")[1:-1] for s in (root/"P4_SEGMENTS.md").read_text(encoding="utf-8-sig").splitlines() if s.startswith(("|a","|b"))]
    ids=["a91","b91","a372","b372","a323"]
    if [r[0] for r in rows]!=ids:raise ValueError("segments")
    code=(root/"P4Segments.lean").read_text(encoding="utf-8-sig")
    if local:
        sys.path.insert(0,str(root.parent/"fangge"/"dual"))
        import layer_links as l
    for seg,key,m,d,name,side in rows:
        n=int(seg[1:])
        method={"里":"some .interior","表":"some .surface","未明示":"none"}[side]
        out={"桂枝汤":"guizhi","四逆汤":"sini"}[name]
        code+=f"\nexample : P4Segments.clause .{seg} = {n} ∧ P4Segments.direct .{seg} = .{out} ∧ P4Segments.explicitSide .{seg} = {method} := by decide\n"
        if local:
            src=l.texts[n]["clause"]
            def verify(route,slots):
                nodes=l.links[route][-2:]
                for (number,_,phrase),span in zip(nodes,slots,strict=True):
                    start=src.find(phrase)
                    if number!=-n or start<0 or src.count(phrase)!=1 or span!=f"{n}[{start},{start+len(phrase)})":
                        raise ValueError("locator")
                a,b=(x[2] for x in nodes)
                if name.replace("汤","湯") not in b:raise ValueError("outlet")
                if [c for c in a if c in "裏表"]!={"里":["裏"],"表":["表"],"未明示":[]}[side]:
                    raise ValueError("side")
            verify(key,(m,d))
            for other in rows:
                if other[1]==key:continue
                try:verify(other[1],(m,d))
                except ValueError:continue
                raise AssertionError("substitution")
            try:verify(key,(m,d.rsplit(",",1)[0]+","+str(int(d.rsplit(",",1)[1][:-1])+1)+")"))
            except ValueError:pass
            else:raise AssertionError("invalid end")
    subprocess.run(["lean","-DwarningAsError=true","--stdin"],input=code,text=True,encoding="utf8",check=True)
    print("5 Lean rows matched", "5 local references and 25 rejections" if local else "original source not checked")

if __name__=="__main__":
    if sys.argv[1:] not in ([],["--local"]):raise SystemExit("optional --local")
    check(bool(sys.argv[1:]))
