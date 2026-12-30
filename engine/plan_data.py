from pathlib import Path
import sys,json,itertools,collections,csv
D=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(D))
import audit113 as e
out=D.parent/(D.name+"-view")
cat=e.catalogue()
rs=e.ruleset([D/"rules"],cat)
rules={r["catalogue"]:r for r in rs}
assert len(rules)==len(rs)==43
def atoms(r):
    return {s["key"]:(s["key"],s["phase"],s["role"],json.dumps(s["value"],ensure_ascii=False)) for s in r["slots"]}
