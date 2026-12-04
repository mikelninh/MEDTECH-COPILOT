"""Synthetic administrative operations data, not live device status or safety advice."""
from datetime import date,timedelta
from collections import Counter
from workshop import DEVICES

AS_OF=date(2026,12,4)
TEAM=[
 {"id":"T01","name":"Alex","role":"Werkstattkoordination","shift":"07:00–15:00","coverage":"Auftragsübersicht & Übergabe"},
 {"id":"T02","name":"Sam","role":"Medizintechnik","shift":"07:00–15:00","coverage":"Gerätedokumentation"},
 {"id":"T03","name":"Robin","role":"Medizintechnik","shift":"09:00–17:00","coverage":"Bestandsabgleich"},
 {"id":"T04","name":"Kim","role":"Servicekoordination","shift":"12:00–20:00","coverage":"Externe Rückmeldungen"},
]
ASSETS=[
 {"asset":"DEMO-017","availability":"unavailable","status_ref":"SYN-STATUS-017","status_date":"2026-12-03"},
 {"asset":"DEMO-024","availability":"unknown","status_ref":"SYN-STATUS-024","status_date":"2026-12-02"},
 {"asset":"DEMO-039","availability":"recorded_available","status_ref":"SYN-STATUS-039","status_date":"2026-12-04"},
]
TASKS=[
 {"id":"W-101","asset":"DEMO-017","title":"Rückmeldung zur Displaymeldung einholen","owner":"T02","due":"2026-12-03","status":"waiting","kind":"service","handover":"Fiktive Rückmeldung des Herstellers fehlt."},
 {"id":"W-102","asset":"DEMO-024","title":"Inventarstatus abgleichen","owner":"T03","due":"2026-12-04","status":"open","kind":"inventory","handover":"Standort im Demo-Register prüfen."},
 {"id":"W-103","asset":"DEMO-039","title":"Dokumentationstermin nachhalten","owner":"T01","due":"2026-12-04","status":"open","kind":"inspection","handover":"Terminbestätigung fehlt."},
 {"id":"W-104","asset":"DEMO-017","title":"Fiktiven Prüftermin koordinieren","owner":"T04","due":"2026-12-08","status":"waiting","kind":"inspection","handover":"Termin extern angefragt."},
 {"id":"W-105","asset":"DEMO-024","title":"Zubehörliste abgleichen","owner":None,"due":"2026-12-07","status":"open","kind":"inventory","handover":"Zuständigkeit klären."},
 {"id":"W-106","asset":"DEMO-039","title":"Schulungsunterlagen indexieren","owner":"T02","due":"2026-12-02","status":"done","kind":"document","handover":"Index erfasst; keine Gerätefreigabe."},
 {"id":"W-107","asset":"DEMO-024","title":"Fiktiven Prüftermin nachhalten","owner":None,"due":"2026-12-19","status":"open","kind":"inspection","handover":"Termininhaber fehlt."},
 {"id":"W-108","asset":"DEMO-017","title":"Servicebericht als Entwurf erfassen","owner":"T02","due":"2026-12-05","status":"open","kind":"service","handover":"Originalnotizen noch nicht zugeordnet."},
]
EVENTS=[
 {"id":"E-001","asset":"DEMO-017","date":"2026-11-12","category":"Displaymeldung"},
 {"id":"E-002","asset":"DEMO-017","date":"2026-11-25","category":"Displaymeldung"},
 {"id":"E-003","asset":"DEMO-024","date":"2026-11-27","category":"Zubehörmeldung"},
 {"id":"E-004","asset":"DEMO-017","date":"2026-12-03","category":"Displaymeldung"},
 {"id":"E-005","asset":"DEMO-039","date":"2026-11-29","category":"Dokumentationsmeldung"},
 {"id":"E-006","asset":"DEMO-024","date":"2026-12-02","category":"Zubehörmeldung"},
]
def validate(tasks=TASKS):
    assets={d["asset"] for d in DEVICES};people={p["id"] for p in TEAM}
    ids=set()
    for t in tasks:
        if t["id"] in ids or t["asset"] not in assets or (t["owner"] is not None and t["owner"] not in people):raise ValueError("Invalid or duplicate task")
        if t["status"] not in ("open","waiting","done"):raise ValueError("Invalid status")
        date.fromisoformat(t["due"]);ids.add(t["id"])
    return True
def active(tasks=TASKS):
    validate(tasks)
    return [t for t in tasks if t["status"]!="done"]
def due_bucket(task,as_of=AS_OF):
    if task["status"]=="done":return "done"
    d=(date.fromisoformat(task["due"])-as_of).days
    return "overdue" if d<0 else "today" if d==0 else "next7" if d<=7 else "later"
def attention(tasks=TASKS,as_of=AS_OF):
    return sorted([t for t in active(tasks) if due_bucket(t,as_of) in ("overdue","today")],key=lambda t:(t["due"],t["id"]))
def inspections(tasks=TASKS,as_of=AS_OF,days=30):
    end=as_of+timedelta(days=days)
    return sorted([t for t in active(tasks) if t["kind"]=="inspection" and date.fromisoformat(t["due"])<=end],key=lambda t:(t["due"],t["id"]))
def availability():
    return Counter(a["availability"] for a in ASSETS)
def workload(tasks=TASKS):
    a=active(tasks)
    return [{"id":p["id"],"name":p["name"],"role":p["role"],"shift":p["shift"],"coverage":p["coverage"],"open":sum(t["owner"]==p["id"] for t in a),"waiting":sum(t["owner"]==p["id"] and t["status"]=="waiting" for t in a)} for p in TEAM]
def unassigned(tasks=TASKS):return [t for t in active(tasks) if t["owner"] is None]
def patterns(as_of=AS_OF,days=30):
    start=as_of-timedelta(days=days-1)
    groups={}
    seen=set()
    for e in EVENTS:
        if e["id"] in seen:continue
        seen.add(e["id"])
        if start<=date.fromisoformat(e["date"])<=as_of:
            groups.setdefault((e["asset"],e["category"]),[]).append(e["id"])
    return [{"asset":a,"category":c,"count":len(ids),"event_ids":ids} for (a,c),ids in sorted(groups.items()) if len(ids)>1]
def assign(tasks,task_id,owner):
    if owner is not None and owner not in {p["id"] for p in TEAM}:raise ValueError("Unknown teammate")
    validate(tasks)
    if not any(t["id"]==task_id and t["status"]!="done" for t in tasks):raise ValueError("Task unavailable")
    return [dict(t,owner=owner) if t["id"]==task_id else dict(t) for t in tasks]
def handover(tasks,as_of=AS_OF,owner=None):
    rows=[t for t in active(tasks) if owner is None or t["owner"]==owner]
    rows.sort(key=lambda t:(t["due"],t["id"]))
    people={p["id"]:p["name"] for p in TEAM}
    return "SYNTHETISCHER ÜBERGABEENTWURF · "+as_of.isoformat()+"\n"+"\n".join(f'{t["id"]} | {t["asset"]} | {people.get(t["owner"],"Nicht zugeteilt")} | {t["due"]} | {t["title"]} | {t["handover"]}' for t in rows)+"\nKeine Gerätefreigabe. Angaben fachlich prüfen."
