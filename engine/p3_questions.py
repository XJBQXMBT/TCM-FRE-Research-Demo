"""Isolated observation policy baseline. No future answers or target formula."""
from collections import Counter
from p2_space import prompt,NeedsStructure,digest
from p2_protocol import respond
from v1_live import signature

def walk_unknown(card,frame,prior=()):
    if any(r["state"] in ("C","X") for r in frame["results"]):
        return [],"clarify"
    if not any(r.get("next") for r in frame["results"]):
        return [],"complete"
    seen=set(prior)
    options=[]
    original=digest(card)
    while True:
        try:ticket,row=prompt(card,frame,seen)
        except NeedsStructure:
            return options,"form" if not options else "no_more_simple"
        if signature(row) in seen or len(options)>=len(frame["results"]):
            raise AssertionError("repeated unknown prompt")
        updated,visited,proof=respond(card,frame,seen,dict(token=ticket["token"],answer="未记"))
        if digest(updated)!=original or digest(card)!=original or proof!=ticket or visited!=seen|{signature(row)}:
            raise AssertionError("unknown wrote evidence or lost scope")
        seen=visited
        options.append(ticket)

def baseline(cards,runs):
    stops=Counter()
    sizes=Counter()
    keys=set()
    for card,frame in zip(cards,runs,strict=True):
        tickets,stop=walk_unknown(card,frame)
        stops[stop]+=1
        sizes[len(tickets)]+=1
        keys.update(t["key"] for t in tickets)
        assert len({t["token"] for t in tickets})==len(tickets)
    print("unknown probes per fresh prefix",sizes,"stops",stops,"distinct keys",len(keys),flush=True)
    assert len(cards)==936 and sum(stops.values())==936
