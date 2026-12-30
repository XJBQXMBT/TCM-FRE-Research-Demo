"""Read-only v1 inventory. Counts archived evidence, never grants acceptance."""
import csv, json, sys
from itertools import combinations
from pathlib import Path
from collections import Counter, defaultdict

root = Path(sys.argv[1])
view = root.with_name(root.name + "-view")
ids = {x["id"] for x in json.loads((root/"catalogue.json").read_text("utf8"))["items"]}
groups = defaultdict(set)
sessions = {}
for line in (view/"index.md").read_text("utf8").splitlines():
    if not line.startswith("|XU"):
        continue
    _, key, group, title, session, code, route, source, _ = line.split("|")
    assert key in ids and source.strip() and route.strip()
    stem, num = session.rsplit(".", 1)
    if stem not in sessions:
        sessions[stem] = json.loads((root.with_name(root.name+"-traces")/(stem+".json")).read_text("utf8"))
    assert 1 <= int(num) <= len(sessions[stem])
    assert any(str(r["route"]) == route for f in sessions[stem][int(num)-1]["frames"] for r in f["results"]), session
    groups[group].add(key)
assert len(ids)==113 and set.union(*groups.values())==ids
assert {k:len(v) for k,v in groups.items()}=={"43":43,"55":55,"15":15}
remaining=set(combinations(sorted(ids),2))
labels=Counter()
with (view/"pairs.csv").open(encoding="utf-8-sig",newline="") as stream:
    rows=csv.reader(stream)
    next(rows)
    for left,_,right,_,label in rows:
        remaining.remove(tuple(sorted((left,right))))
        labels[label]+=1
assert not remaining
print("M1 indexed routes",len(ids),"M4 static projection only",dict(labels))
