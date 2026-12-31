"""Read-only condition inventory. No text or evidence is sent to the inference kernel."""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
from p2_registry import registry

def gaps():
    return [line for line in (Path(__file__).resolve().parents[1]/"P2_GAPS.md").read_text("utf8").splitlines()
            if line.startswith("|") and not line.startswith(("|条件键|","|---"))]

def catalogue(lines):
    book=registry()
    encoded="\n".join(sorted(lines)).encode()
    if hashlib.sha256(encoded).hexdigest()!="5b5441875973298a0af210d61369a482c2ff062cd549b1f88a305682cefc3a26":
        raise ValueError("gap inventory drift")
    out={k:dict(key=k,policy=p,families=f,status="baseline",detail="至少一处条件定位",
                gap_routes=[],clinical_alias_authorized=False) for k,(p,f) in book.items()}
    seen=set()
    for line in lines:
        _,key,family,role,refs,_=line.split("|")
        if key in seen or family!=",".join(book[key][1]) or not refs:raise ValueError("invalid row")
        seen.add(key)
        status={"位置待审":"pending","仅解释":"interpretation","§12 前评→§34，局部草稿":"prior"}.get(role,"context")
        out[key].update(status=status,detail=role,gap_routes=refs.split(", "))
    if Counter(v["status"] for v in out.values())!=Counter(baseline=399,pending=41,prior=4,interpretation=5,context=29):
        raise ValueError("coverage changed")
    # Route annotations are partial. Absence here never authorizes current-exam reuse.
    prior={"taiyang_wind_context","cold_aversion","fever","dry_retching","self_sweat","nasal_noise"}
    for k,row in out.items():
        roles={r:row["detail"] for r in row["gap_routes"]}
        if k in prior:
            roles["034"]="§12 前评→§34，局部草稿"
        row["route_roles"]=roles
    return out

def scope_note(index,key,route):
    """Aggregate key coverage is not review of any particular occurrence."""
    row=index[key]
    return dict(key_status=row["status"],scope_policy=row["policy"],
                route_note=row["route_roles"].get(route),
                clinical_alias_authorized=False)

if __name__=="__main__":
    lines=gaps()
    book=catalogue(lines)
    if len(sys.argv)==3:
        k=sys.argv[2]
        if k not in book:raise SystemExit("未登记条件键")
        print(json.dumps(book[k],ensure_ascii=False))
    else:
        from p2_review_gate import controls as review_controls
        from p2_span_gate import controls as span_controls
        review_controls()
        span_controls()
        assert catalogue(lines[::-1])==book
        assert book["fever"]["status"]=="prior"
        assert book["self_sweat"]["route_roles"]=={"034":"§12 前评→§34，局部草稿","233":"位置待审"}
        assert book["dry_retching"]["status"]=="baseline"
        assert book["dry_retching"]["route_roles"]=={"034":"§12 前评→§34，局部草稿"}
        assert book["self_sweat"]["status"]=="pending" and set(book["self_sweat"]["gap_routes"])=={"034","233"}
        assert scope_note(book,"dry_retching","034")["key_status"]=="baseline"
        assert scope_note(book,"dry_retching","034")["route_note"]=="§12 前评→§34，局部草稿"
        assert scope_note(book,"self_sweat","233")["route_note"]=="位置待审"
        assert scope_note(book,"self_sweat","034")["route_note"]!="位置待审"
        assert scope_note(book,"self_sweat","34")["route_note"] is None
        for k,row in book.items():
            assert scope_note(book,k,"")["route_note"] is None
            assert not scope_note(book,k,"")["clinical_alias_authorized"]
        assert all(not row["clinical_alias_authorized"] for row in book.values())
        for bad in (lines[1:],lines+[lines[0]],lines[:-1]+[lines[0]],[lines[0].replace("104","105")]+lines[1:]):
            try:catalogue(bad)
            except ValueError:continue
            raise AssertionError("unchecked metadata")
        print(len(book),Counter(row["status"] for row in book.values()),"4 alterations rejected")
