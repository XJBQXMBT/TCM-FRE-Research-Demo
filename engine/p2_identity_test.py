from v1_cohort import sessions
from v1_live import e,rs,cat,shutil
cases=[]
meta=[]
for i,route,indices in [(405,"393",[1,2,3]),(414,"149",[1,4]),(418,"159",[1,4,6]),
                         (429,"034",[1]),(438,"315",[2,3,6]),(444,"025",[0,4,5,6,7])]:
    s=sessions[i][1]
    a=[r for r in s["answers"] if r]
    def add(index,kind,records):
        cases.append(dict(s["initial"],records=records))
        meta.append((route,index,kind,a[index]["key"]))
    add(0,"base",a)
    for j in indices:
        add(j,"omit",a[:j]+a[j+1:])
        field="ref" if a[j]["ref"] else "assessment"
        add(j,"swap",a[:j]+[dict(a[j],**{field:"foreign"})]+a[j+1:])
    if i==438:
        add(2,"replace_record_id",a[:2]+[dict(a[2],id="new-treatment")]+a[3:])
    if i==444:
        add(0,"ambiguous_groups",[dict(r,ref="other-group") if r["key"]=="current_group_malaria_like" else r for r in a[1:]])
frames=e.batch(cases,rs,cat,shutil.which("lean"),True,True,e.old15(),e.temporal_registrations())
errors=[]
for (route,j,kind,k),f in zip(meta,frames,strict=True):
    row,=[r for r in f["results"] if r["route"]==route]
    want="Y" if kind=="base" else ("X" if k=="post_purge_epigastric_hard" else "U")
    # §25 selectGroup derives the unique hint. §315 refers to the treatment record ID.
    if (route,j,kind) in {("025",0,"omit"),("315",2,"swap")}:want="Y"
    if row["state"]!=want or bool(row.get("candidate"))!=(want=="Y"):
        errors.append((route,j,kind,k,row["state"]))
print("replays",len(frames),"discrepancies",errors)
assert len(frames)==42 and not errors
