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

def check(rows,lines):
    entries=collect(rows,lines)
    print("roles",Counter(k for _,k,_,_ in entries))
    rejected=0
    for t,k,a,b in entries:
        for other in ("preface","verse","modification","note"):
            if other==k:continue
            if (t,other,a,b) in entries:raise AssertionError("role collision")
            rejected+=1
    print("rejected role swaps",rejected)
    return entries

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
    entries=check(rows,lines)
    assert {(462,"note",469,469),(462,"preface",464,464)}<=entries
elif sys.argv[1:]:raise SystemExit("optional --local")
else:print("synthetic only")
