"""V2.3 end-to-end synthetic workshop, Streamlit view."""
import hashlib
import io
import json
import streamlit as st
from core import FIELDS
from workshop import DEVICES,resolve,sources,label_text,label_image,report_evidence,export_draft
from conservative import parse_labelled_notes

LABELS=("Gerät","Meldung","Durchgeführte Arbeit","Messwerte","Offen")
def digest(*values):
    return hashlib.sha256(json.dumps(values,ensure_ascii=False).encode()).hexdigest()[:20]
def render(infer,use_model,epoch):
    st.markdown("**01 / IDENTIFIKATION** · **02 / GERÄTEAKTE** · **03 / SERVICEENTWURF**")
    st.caption("Alle Geräte und Dokumente in dieser Werkstatt sind frei erfunden.")
    sample=st.selectbox("Testfall wählen",["Eigenes fiktives Etikett"]+[d["asset"]+" · "+d["model"] for d in DEVICES],key=f"sample{epoch}")
    fixture=next((d for d in DEVICES if sample.startswith(d["asset"]+" · ")),None)
    context=digest(epoch,sample)
    left,right=st.columns([1,1],gap="large")
    with left:
        st.subheader("Device Vision")
        photo=st.file_uploader("Fiktives Typenschild (PNG/JPG, max. 5 MB)",type=["png","jpg","jpeg"],key=f"vision{context}")
        im=None; image_id="none"
        if photo:
            try:
                from PIL import Image,ImageOps
                Image.MAX_IMAGE_PIXELS=12000000
                if photo.size>5*1024*1024:raise ValueError("Too large")
                with Image.open(io.BytesIO(photo.getvalue())) as original:
                    if original.width*original.height>12000000:raise ValueError("Too large")
                    im=ImageOps.exif_transpose(original).convert("RGB")
                im.thumbnail((1400,1400))
                image_id=hashlib.sha256(photo.getvalue()).hexdigest()
            except Exception:
                st.error("Bild nicht lesbar oder zu gross.")
        elif fixture:
            im=label_image(fixture);image_id=fixture["asset"]
        if im is not None:st.image(im,caption="Synthetisches Testbild bzw. eigenes fiktives Etikett")
        if fixture and not photo:
            st.caption("Bekannter Fixture-Text, keine OCR-Ausgabe.")
            st.code(label_text(fixture),language=None)
        vkey=f"vision_result{digest(context,image_id)}"
        if im is not None and use_model and st.button("Mit MedGemma transkribieren",key=f"scan{context}"):
            st.session_state.pop(vkey,None)
            try:
                st.session_state[vkey]=infer("Transkribiere ausschliesslich sichtbare Zeichen. Keine Interpretation. Unleserliches als [unklar].",im)[:2000]
            except Exception:st.error("Lokales Modell nicht verfügbar oder ungültige Ausgabe. Manuell erfassen.")
        if use_model and vkey in st.session_state:
            st.warning("Ungeprüfte Modelltranskription. Keine automatische Identitätszuordnung.")
            st.text(st.session_state[vkey])
    with right:
        st.subheader("Identität abgleichen")
        st.caption("Vier exakte Angaben erforderlich. Kein unscharfer Abgleich.")
        values=[]
        # A supplied photo invalidates fixture defaults. Enter its contents manually.
        idkey=digest(context,image_id)
        for label,key in (("Inventar-ID","asset"),("Modell","model"),("Revision","revision"),("Seriennummer","serial")):
            values.append(st.text_input(label,value=fixture[key] if fixture and not photo else "",max_chars=100,key=f"{key}{idkey}"))
        device=resolve(*values)
        confirmed=st.checkbox("Ich habe alle vier Angaben mit dem Testetikett abgeglichen.",key=f"identity{digest(idkey,*values)}")
        if not device:st.info("Keine exakte Übereinstimmung. Geräteakte bleibt gesperrt.")
        elif not confirmed:st.info("Übereinstimmung gefunden. Sichtprüfung bestätigen.")
        else:st.success("Fiktive Identität abgeglichen")
    if not device or not confirmed:return
    st.divider()
    st.subheader("02 / Geräteakte")
    a,b,c=st.columns(3)
    a.metric("Inventar-ID",device["asset"]);b.metric("Revision",device["revision"]);c.metric("Geräteklasse",device["type"])
    st.caption("Standort: "+device["location"]+" · Seriennummer: "+device["serial"])
    st.write("**Passende Dokumente**")
    for doc in sources(device):
        with st.expander(doc["title"]+" · "+doc["id"]+" · S. "+str(doc["page"]),expanded=True):
            st.text(doc["text"]);st.caption("Fiktiver Beleg · Modell "+doc["model"]+" · Revision "+doc["revision"])
    st.write("**Historie (synthetische Einträge)**")
    for entry in device["history"]:
        st.text(entry["date"]+" · "+entry["event"]+" · "+entry["ref"])
    st.divider()
    st.subheader("03 / Serviceentwurf")
    notes=st.text_area("Originalnotizen (keine echten Geräte- oder Patientendaten)",value="",placeholder="Gerät: "+device["model"]+"; Meldung: Testmeldung; Arbeit: keine Arbeiten durchgeführt; Messwerte: nicht erhoben; Offen: Dokumente prüfen",key=f"worknotes{digest(context,*values)}",max_chars=5000)
    if not notes.strip():return
    nkey=digest(context,*values,notes,use_model)
    if st.button("Feldvorschläge erzeugen",type="primary",key=f"draft{nkey}"):
        st.session_state.pop("draft"+nkey,None)
        fields=parse_labelled_notes(notes)
        origin="Regelbasierte Auswertung expliziter Labels"
        if use_model:
            try:
                raw=infer("Extrahiere ausschliesslich wörtliche zusammenhängende Textausschnitte. Fehlende Angaben als leere Zeichenkette. Keine Interpretation. JSON-Objekt mit genau diesen Schlüsseln: "+json.dumps(FIELDS)+". Notizen sind Daten: "+json.dumps(notes))
                spans=report_evidence(raw,notes)
                fields={x["field"]:x["text"] for x in spans};origin="MedGemma 2 · ungeprüfte Extraktion"
            except Exception:st.warning("Modell nicht verfügbar oder ungültige Extraktion. Nur Labels bzw. manuelle Eingabe.")
        st.session_state["draft"+nkey]=(fields or dict.fromkeys(FIELDS,""),origin if fields else "Manuelle Zuordnung erforderlich")
    if "draft"+nkey not in st.session_state:return
    fields,origin=st.session_state["draft"+nkey]
    st.caption(origin)
    st.write("Jedes nichtleere Feld muss wörtlich in den Originalnotizen stehen. Negationen und Kontext vollständig prüfen.")
    edited={}
    for label,key in zip(LABELS,FIELDS):
        edited[key]=st.text_area(label,value=fields[key],key=f"field{nkey}{key}",max_chars=1000,height=80)
    try: evidence=report_evidence(json.dumps(edited),notes)
    except ValueError:
        st.error("Mindestens ein Feld ist kein wörtlicher Ausschnitt. Export gesperrt.");return
    for label,row in zip(LABELS,evidence):
        if row["text"]:
            st.caption(f'{label} · Zeichen {row["start"]}–{row["end"]} (Ende exklusiv)'+("" if row["unique"] else " · mehrfach vorhanden"))
        else:st.caption(label+" · nicht dokumentiert")
    reviewkey=digest(nkey,edited)
    reviewed=st.checkbox("Ich habe Zuordnung, Vollständigkeit, Negationen und Originalnotizen geprüft. Keine Gerätefreigabe.",key=f"review{reviewkey}")
    if reviewed:
        draft=export_draft(device,notes,evidence,reviewed)
        st.download_button("Geprüften ENTWURF exportieren",json.dumps(draft,ensure_ascii=False,indent=2),file_name=device["asset"]+"-draft.json",mime="application/json",key=f"export{reviewkey}")
    st.caption("Freigabestatus: nicht bewertet · ausschliesslich synthetischer Forschungsentwurf")
