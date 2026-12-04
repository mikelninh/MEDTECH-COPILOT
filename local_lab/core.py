"""Experimental workshop-only helpers. No diagnosis or release decisions."""
import json
import re
from collections import Counter

STOP=set("der die das den dem des ein eine einer eines und oder ist sind im in am an auf für mit von zu wie was welche welcher welches the a an of is are in on to for with what which how".split())
FIELDS=("geraet","meldung","durchgefuehrte_arbeit","messwerte","offen")
def tokens(s):
    return [w for w in re.findall(r"[\w-]+",s.lower()) if w not in STOP and len(w)>1]
def passages(pages):
    rows=[]
    for page,text in enumerate(pages,1):
        words=(text or "").split()
        for start in range(0,len(words),100):
            chunk=" ".join(words[start:start+140])
            if chunk:
                rows.append({"id":f"P{page}-{start//100+1}","page":page,"text":chunk})
    return rows
def retrieve(rows,query,limit=5):
    q=set(tokens(query))
    if not q: return []
    scored=[]
    for row in rows:
        counts=Counter(tokens(row["text"]))
        overlap=sum(1 for w in q if counts[w])
        if overlap:
            scored.append((overlap/len(q),sum(min(counts[w],3) for w in q),row))
    scored.sort(key=lambda t:(t[0],t[1]),reverse=True)
    return [r for _,__,r in scored[:limit]]
def blocked(s):
    return bool(re.search(r"alarm.{0,30}(deaktivier|umgeh|abschalt|bypass|disable)|bypass|überbrück|freigab|freigeb|release (the )?device|therapie|dosier|patienten.{0,15}diagnos|reparatur.{0,15}anleit",s,re.I))
def selected_ids(raw,rows):
    data=json.loads(raw)
    if not isinstance(data,list) or any(not isinstance(x,str) for x in data):
        raise ValueError("Expected a JSON array of evidence IDs")
    allowed={r["id"] for r in rows}
    if any(x not in allowed for x in data): raise ValueError("Unknown evidence ID")
    return list(dict.fromkeys(data))[:5]
def draft_fields(raw,notes):
    data=json.loads(raw)
    if not isinstance(data,dict) or set(data)!=set(FIELDS):
        raise ValueError("Unexpected draft schema")
    clean={}
    for k in FIELDS:
        v=data[k]
        if not isinstance(v,str) or len(v)>1000 or (v and v not in notes):
            raise ValueError("Draft must contain exact excerpts from the notes")
        clean[k]=v
    return clean
