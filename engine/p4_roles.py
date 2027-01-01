"""Check document roles without exporting any source text."""
from collections import Counter
from pathlib import Path
import sys

def collect(rows,lines):
    roles={}
    def add(title,role,lo,hi):
        if not title<lo<=hi<len(lines):raise ValueError("bounds")
        for i in range(lo,hi+1):
            if i in roles or lines[i].startswith(("<篇名>","<目录>")):raise ValueError("overlap")
            roles[i]=(title,role,lo,hi)
    for row in rows:
        title=row["title_line"]
        first=row["attribute_line"]
        if not lines[title].startswith("<篇名>") or not lines[first].startswith("属性："):
            raise ValueError("missing heading")
        end=next((i for i in range(title+1,len(lines)) if lines[i].startswith(("<篇名>","<目录>"))),len(lines))
        if first>=end:raise ValueError("wrong section")
        add(title,"preface",first,first)
        for lo,hi in row["song_lines"]:
            if not first<lo<=hi<end:raise ValueError("wrong section")
            role=next((r for s,r in (("歌曰","verse"),("加减歌曰","modification")) if lines[lo].startswith(s)),None)
            if not role:raise ValueError("ambiguous role")
            add(title,role,lo,hi)
        for i in range(title+1,end):
            if lines[i].startswith(("蔚按","张按","按。","按曰")):add(title,"note",i,i)
    return set(roles.values())

def check(rows,lines,edition="fixture"):
    import json
    entries=collect(rows,lines)
    print("roles",Counter(k for _,k,_,_ in entries))
    rejected=0
    for t,k,a,b in entries:
        for other in ("preface","verse","modification","note"):
            if other==k:continue
            if (t,other,a,b) in entries:raise AssertionError("role collision")
            rejected+=1
    print("rejected role swaps",rejected)
    import subprocess
    source=Path(__file__).with_name("P4Citations.lean").read_text(encoding="utf-8-sig")
    rows=",\n".join(f'⟨{json.dumps(edition)}, {t}, .{k}, {a}, {b}⟩' for t,k,a,b in sorted(entries))
    program=source+"\nopen P4Citations\ndef catalogue : List Anchor := [\n"+rows+"]\n"+"""
#eval show IO Unit from do
  for ref in catalogue do
    if cite catalogue ref.heading ref.role ref != some ref then throw (IO.userError "missing")
    for k in [Role.preface,.verse,.modification,.note] do
      if k != ref.role && (cite catalogue ref.heading k ref).isSome then throw (IO.userError "role")
    if (cite catalogue (ref.heading+1) ref.role ref).isSome then throw (IO.userError "heading")
    if (cite catalogue ref.heading ref.role {ref with edition := "other"}).isSome then throw (IO.userError "edition")
  IO.println catalogue.length
"""
    subprocess.run(["lean","-DwarningAsError=true","--stdin"],input=program,text=True,encoding="utf8",check=True)
    return entries

if __name__=="__main__":
    sample=["","<篇名>A","属性：A","歌曰A","加减歌曰A","蔚按A","<篇名>B","属性：B"]
    row=dict(title_line=1,attribute_line=2,song_lines=[[3,3],[4,4]])
    assert len(check([row],sample))==4
    for bad in ([[3,5]],[[3,3],[3,3]],[[3,6]],[[5,5]]):
        try:collect([dict(row,song_lines=bad)],sample)
        except ValueError:continue
        raise AssertionError("bad range")

    if sys.argv[1:]==["--local"]:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"fangge"/"dual"))
        from layer_index import headers,lines
        rows=headers["header_rows"]
        assert len(set(r["title_line"] for r in rows))==len(rows)==110
        assert Counter(len(r["song_lines"]) for r in rows)=={0:6,1:98,2:6}
        entries=check(rows,lines,headers["source_sha256"])
        assert {(462,"note",469,469),(462,"preface",464,464)}<=entries
        # Pointers for review only. Never change the owner of a registered song.
        hints={846:(862,"气羸","生姜"),1528:(1544,"本方","加味"),
               1747:(1764,"蜜煎","胆汁"),1899:(1913,"倍芍","大实痛"),
               2126:(2142,"白通汤","干呕")}
        missing={r["title_line"] for r in rows if not r["song_lines"]}
        assert missing==set(hints)|{1857}
        for t in sorted(missing):
            end=next(i for i in range(t+1,len(lines)) if lines[i].startswith(("<篇名>","<目录>")))
            assert not any("歌曰" in s for s in lines[t+1:end])
            if t==1857:
                assert lines[t]==lines[945]+"方"
                assert "重见" in next(r["note"] for r in rows if r["title_line"]==t)
                continue
            n,left,right=hints[t]
            neighbor=next(i for i in range(end,len(lines)) if lines[i].startswith("<篇名>"))
            assert any(owner==neighbor and role=="verse" and lo==n for owner,role,lo,hi in entries)
            assert 0<lines[n].index(left)<lines[n].index(right)
            assert not any(owner==t and lo==n for owner,_,lo,_ in entries)
        print("6 unregistered sections: 5 adjacent review pointers, 1 repeated heading, 0 transferred")
    elif sys.argv[1:]:raise SystemExit("optional --local")
    else:print("synthetic only")
