from itertools import combinations
from collections import Counter
def compare(items):
    base={k:frozenset(a) for k,(a,b) in items.items()}
    full={k:base[k]|frozenset(b) for k,(a,b) in items.items()}
    effects=Counter()
    for x,y in combinations(sorted(items),2):
        if not base[x] or not base[y]:
            effects["missing baseline"]+=1
        elif base[x]!=base[y]:
            effects["already different"]+=1
        elif not items[x][1] or not items[y][1]:
            effects["incomplete notes"]+=1
        else:
            effects["split" if full[x]!=full[y] else "same"]+=1
    return effects

if __name__=="__main__":
    import sys
    from pathlib import Path
    test={1:({"a"},{"b"}),2:({"a"},{"c"}),3:({"a"},set()),4:(set(),{"c"}),5:({"a"},{"b"})}
    assert compare(test)=={"missing baseline":4,"incomplete notes":3,"split":2,"same":1}
    print("synthetic: missing notes never counted as a split")
    if sys.argv[1:]==["--local"]:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"fangge"/"dual"))
        from layer_index import headers,lines,scan,table
        from p4_roles import collect
        anchors=collect(headers["header_rows"],lines)
        items={r["title_line"]:(set(),set()) for r in headers["header_rows"]}
        for title,role,start,end in sorted(anchors):
            if role not in ("preface","note"):continue
            for hit in scan("",lines[start]):
                kind,word,_=hit.split()
                if kind not in ("病证","病机线索","处置待辨"):continue
                items[title][int(role=="note")].add((kind,word.translate(table)))
        assert len(items)==110
        print("heads with preface, note, both, new marker",sum(bool(a) for a,b in items.values()),sum(bool(b) for a,b in items.values()),sum(bool(a and b) for a,b in items.values()),sum(bool(b-a) for a,b in items.values()))
        result=compare(items)
        print(result)
        assert result=={"missing baseline":3580,"already different":2235,"incomplete notes":173,"split":5,"same":2}
        for x,y in combinations(items,2):
            if compare({x:items[x],y:items[y]})["split"]: print("review",x,y)
    elif sys.argv[1:]:raise SystemExit("optional --local")
