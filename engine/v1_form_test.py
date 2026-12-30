from v1_form import enter,options

def replay(card,frame,a):
    value=a["value"]
    seq=iter([str(options(frame).index(a["key"])+1),a["state"],a["id"],a["assessment"],
              str(a["at"]),str(a["visible"]),a["ref"] or "",
              "#"+str(value) if type(value) is int else value or "","OK"])
    updated=enter(card,frame,lambda _:next(seq),lambda *args:None)
    assert updated==dict(card,records=card["records"]+[a])
    return updated
