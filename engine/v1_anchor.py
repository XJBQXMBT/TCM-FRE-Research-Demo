import re,json
external = {"XU113-111","XU113-112"}

def inspect(items,key, session, route, location):
    item = items[key]
    name = item["name"]
    doc = key in external
    matches = [r for r in session["frames"][-1]["results"]
               if str(r["route"]) == route and r["state"] == ("documentary" if doc else "Y")
               and r.get("catalogue",key)==key and
               (r.get("documentary_outlet") if doc else r.get("candidate"))==name]
    if len(matches)!=1:
        return "identity"
    r=matches[0]
    if doc and (r.get("candidate") or r.get("role")!="documentary_external_not_treatment"):
        return "role"
    inputs=json.dumps([session["initial"]]+[f.get("answer") for f in session["frames"]],ensure_ascii=False)
    if not session["initial"]["seed"] or any(t in inputs for t in [name,key,route if not route.isdigit() else key]):
        return "input"
    src=r["source"]
    loc=src if isinstance(src,str) else str(src.get("clause") or src.get("location"))
    if loc!=location:
        return "location"
    clause=int(loc) if loc.isdigit() else int(re.search(r"§(\d+)",loc)[1])
    anchors=[a for a in item["anchors"] if a["clause"]==clause]
    if not anchors:
        return "clause"
    spans=[]
    if isinstance(src,dict) and "column" in src:
        spans.append((src["column"],src["start"],src["end"]))
    else:
        for part in ([loc] if not doc else [x["location"] for x in src["anchors"]]):
            m=re.search(r"\[(\d+),(\d+)\)",part)
            if m: spans.append((re.search(r"C\d",part)[0],int(m[1]),int(m[2])))
    if not any(col=="C"+str(a["column"]) and lo<=a["start"]<a["end"]<=hi
               for a in anchors for col,lo,hi in spans):
        return "span"
    return "external" if doc else "named"
