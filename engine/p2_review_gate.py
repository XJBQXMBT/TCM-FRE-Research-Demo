"""Read-only approval audit. Never issues permissions or loads private data by default."""
from collections import Counter

def tally(rows):
    result=Counter()
    for row in rows:
        if not isinstance(row,dict) or row.get("approval_status")!="not_approved":
            raise ValueError("review status missing or changed; separately verify provenance and scope")
        if not isinstance(row.get("status"),str) or not row["status"].strip():
            raise ValueError("missing mapping status")
        result[row["status"]]+=1
    return result

def controls():
    base=dict(status="exact_match",approval_status="not_approved")
    assert tally([base])==Counter(exact_match=1)
    for bad in [dict(status="exact_match"),dict(base,approval_status=True),
                dict(base,approval_status="approved"),dict(base,status=""),None]:
        try:tally([base,bad])
        except ValueError:continue
        raise AssertionError("status drift missed")
    print("candidate-only controls passed; zero authority")

if __name__=="__main__":
    if not __debug__:raise SystemExit("assertions required")
    controls()
