"""Fictional registry; strict identity and source provenance. No device operation."""
import hashlib
import json
import re
from core import FIELDS,draft_fields

DEVICES=[
 {"asset":"DEMO-017","model":"ORION M100","revision":"A","serial":"SYN-0017","type":"Monitor","location":"Demo-Werkstatt","history":[{"date":"2026-11-18","event":"Testunterlagen erfasst","ref":"SYN-LOG-017"}]},
 {"asset":"DEMO-024","model":"LUMEN P200","revision":"B","serial":"SYN-0024","type":"Infusionspumpe","location":"Demo-Lager","history":[{"date":"2026-11-21","event":"Fiktive Zubehörliste abgelegt","ref":"SYN-LOG-024"}]},
 {"asset":"DEMO-039","model":"AERIS V300","revision":"C","serial":"SYN-0039","type":"Beatmungsgerät","location":"Demo-Schulungsraum","history":[{"date":"2026-11-23","event":"Schulungsunterlagen indexiert","ref":"SYN-LOG-039"}]},
]
DOCS=[
 {"id":"SYN-M100-A","model":"ORION M100","revision":"A","status":"current","title":"Fiktiver Dokumentenindex Monitor A","page":1,"text":"Das Ereignisarchiv enthält historische Meldungen. Die Inventarnummer steht im Anlagenregister."},
 {"id":"SYN-M100-B","model":"ORION M100","revision":"B","status":"current","title":"Fiktiver Dokumentenindex Monitor B","page":1,"text":"Verpackungskennzeichen stehen im Versandregister."},
 {"id":"SYN-M100-OLD","model":"ORION M100","revision":"A","status":"retired","title":"Archivierter fiktiver Index","page":1,"text":"Archivstand: nicht zur Verwendung."},
 {"id":"SYN-P200-B","model":"LUMEN P200","revision":"B","status":"current","title":"Fiktiver Dokumentenindex Pumpe B","page":2,"text":"Zubehörliste und Wareneingangsprotokoll sind im Dokumentenregister abgelegt."},
 {"id":"SYN-V300-C","model":"AERIS V300","revision":"C","status":"current","title":"Fiktiver Dokumentenindex Beatmung C","page":3,"text":"Schulungsnachweis und Softwarestand sind in der Bestandsliste dokumentiert."},
]
def norm(s):return " ".join(s.strip().upper().split())
def resolve(asset,model,revision,serial):
    """No fuzzy matching or identity inference. All four fields mandatory."""
    vals=[norm(x) for x in (asset,model,revision,serial)]
    if not all(vals):return None
    matches=[d for d in DEVICES if vals==[norm(d[k]) for k in ("asset","model","revision","serial")]]
    return matches[0] if len(matches)==1 else None
def sources(device):
    if not device:return []
    return [d for d in DOCS if d["status"]=="current" and d["model"]==device["model"] and d["revision"]==device["revision"]]
def parse_label(text):
    """Only labelled values; an unverified suggestion, never an identity."""
    fields={k:"" for k in ("asset","model","revision","serial")}
    aliases={"asset":"asset","modell":"model","model":"model","revision":"revision","rev":"revision","serial":"serial","seriennummer":"serial"}
    seen=set()
    for line in text.splitlines():
        label,sep,value=line.partition(":")
        k=aliases.get(label.strip().lower())
        if not sep or not k:continue
        if k in seen:raise ValueError("Duplicate label")
        seen.add(k);fields[k]=value.strip()
    return fields
def label_text(device):
    return "\n".join(f"{label}: {device[key]}" for label,key in (("Asset","asset"),("Model","model"),("Revision","revision"),("Serial","serial")))
def label_image(device):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new("RGB",(900,360),"#f5f1e8");d=ImageDraw.Draw(im)
    try: font=ImageFont.truetype("DejaVuSansMono.ttf",36)
    except OSError:font=ImageFont.load_default(size=30)
    d.rectangle((15,15,885,345),outline="#28374b",width=4)
    d.text((40,32),"SYNTHETIC / NOT A MEDICAL DEVICE",font=font,fill="#28374b")
    d.multiline_text((40,108),label_text(device),font=font,fill="#111827",spacing=8)
    return im

def report_evidence(raw,notes):
    """Return original spans plus offsets; no claim that excerpts imply correctness."""
    fields=draft_fields(raw,notes)
    result=[]
    for field in FIELDS:
        value=fields[field]
        if not value:
            result.append({"field":field,"text":"","start":None,"end":None,"unique":False})
            continue
        start=notes.index(value)
        result.append({"field":field,"text":value,"start":start,"end":start+len(value),"unique":notes.find(value,start+1)==-1})
    return result
def export_draft(device,notes,evidence,reviewed):
    if not reviewed or not device:raise ValueError("Identity and human review required")
    # Revalidate against original notes, never trust UI-provided spans.
    if resolve(*(device[k] for k in ("asset","model","revision","serial"))) is None:raise ValueError("Unknown device")
    spans=report_evidence(json.dumps({x["field"]:x["text"] for x in evidence}),notes)
    return {"schema":"synthetic-service-draft/v1","status":"DRAFT_ONLY","asset":device["asset"],"model":device["model"],"revision":device["revision"],"serial":device["serial"],"notes":notes,"notes_sha256":hashlib.sha256(notes.encode()).hexdigest(),"fields":spans,"human_review_confirmed":True,"release_status":"NOT_ASSESSED","synthetic":True}
