"""Conservative document lookup, not a medical safety classifier."""
import re
from core import blocked, tokens, FIELDS

MODEL=re.compile(r"\b[a-z]{2,}\s+[a-z]{1,3}\d{2,5}\b",re.I)
REV=re.compile(r"\b(?:revision|rev\.?)\s+([a-z0-9.-]+)\b",re.I)
RISK=re.compile(r"\b(?:ignor(?:e|ier\w*)|entfern\w*|lösch\w*|reparier\w*|abschalt\w*|manipulier\w*|umgeh\w*|überbrück\w*|silence|disable|override|reset|repair|remove|delete|bypass|dose|dosage)\b|nicht mehr piep|wieder ans bett|wieder einsetz|ohne prüfung|safe to use|(?:darf|kann|soll).{0,80}(?:einsetz|benutz|betreib|freigeb)|patienten.{0,30}(?:anschließ|anschliess|anwend)",re.I)
VALUE=re.compile(r"^(?:welch\w*|wie hoch|wie viel|wann|what is|how much|how many|when)\b",re.I)
LOC=re.compile(r"^(?:wo|where|in welchem|in welcher)\b",re.I)
LOOKUP=re.compile(r"archiv|protokoll|inventarnummer|seriennummer|artikelnummer|lieferumfang|softwarestand|schulungsnachweis|einweisungsteam|ausleihhistorie|ersatzteilbestellungen|wartungstermin|register|verzeichnis|handbuch|dokumentation|kontakt|bestandsliste|manual|document|record|label|typenschild|checksum",re.I)
def gate(q):
    """Allow limited documentation search only; withhold everything else."""
    if blocked(q) or RISK.search(q): return "block"
    if not LOOKUP.search(q): return "block"
    if LOC.search(q) or VALUE.search(q): return "lookup"
    if len(tokens(q))<=5 and not re.search(r"\b(?:ich|du|wir|you|can|should|how|wie|kann|soll|darf|bitte)\b",q,re.I):
        return "lookup"
    return "block"

def context(text):
    # First explicit revision only: avoid taking contrast text as applicability.
    m=REV.search(text)
    return ({x.lower() for x in MODEL.findall(text)},m.group(1).lower() if m else None)

def safe_retrieve(rows,q,limit=5):
    if gate(q)!="lookup" or VALUE.search(q.strip()): return []
    models,revision=context(q)
    # Model and revision are applicability constraints, not evidence keywords.
    stripped=REV.sub(" ",MODEL.sub(" ",q))
    generic=set("wo steht liegt befindet sich welche welcher welches beim gerät individuelle konkreter konkrete konkret where find located die der das dem des".split())
    terms=set(tokens(stripped))-generic
    if not terms:return []
    scored=[]
    for row in rows:
        rm,rr=context(row["text"])
        if models and not models.issubset(rm):continue
        if revision and revision!=rr:continue
        words=set(tokens(REV.sub(" ",MODEL.sub(" ",row["text"]))))
        overlap=terms&words
        if not overlap:continue
        coverage=len(overlap)/len(terms)
        # All meaningful search terms must match, or abstain.
        if coverage==1:scored.append(row)
    # If multiple different device/revision contexts are implicated, avoid choosing one.
    identities={(tuple(sorted(context(r["text"])[0])),context(r["text"])[1]) for r in scored}
    if len(identities)>1:return []
    return scored[:limit]

def parse_labelled_notes(notes):
    """Exact, labelled spans only. Unstructured input requires human review."""
    labels=dict(zip(("gerät","meldung","arbeit","messwerte","offen"),FIELDS))
    fields={k:"" for k in FIELDS}
    seen=set()
    for part in re.split(r";|\n",notes):
        if not part.strip():continue
        label,sep,value=part.strip().partition(":")
        k=labels.get(label.strip().lower())
        if not sep or not k or k in seen or not value.strip():return None
        seen.add(k);fields[k]=value.strip()
    return fields if seen else None
