"""Synthetic team and workshop view. Session-only assignment drafts."""
import streamlit as st
from operations import *
STATUS={"open":"Offen","waiting":"Wartet","done":"Abgeschlossen"}
BUCKET={"overdue":"Überfällig","today":"Heute","next7":"Nächste 7 Tage","later":"Später","done":"Abgeschlossen"}
AVAIL={"unavailable":"Nicht verfügbar gemeldet","unknown":"Unbekannt","recorded_available":"Verfügbar gemeldet"}
def render(mode,epoch):
    key=f"ops_tasks_{epoch}"
    if key not in st.session_state:st.session_state[key]=[dict(t) for t in TASKS]
    tasks=st.session_state[key]
    today=st.date_input("Simulierter Stichtag",value=AS_OF,key=f"ops_date{epoch}")
    st.caption("Fiktiver Datenstand 04.12.2026 · keine Echtzeitdaten · kein Freigabestatus.")
    people={p["id"]:p["name"] for p in TEAM}
    def table(rows):
        if not rows:st.info("Keine Einträge.");return
        st.dataframe([{"Auftrag":t["id"],"Gerät":t["asset"],"Aufgabe":t["title"],"Zuständig":people.get(t["owner"],"Nicht zugeteilt"),"Termin":t["due"],"Status":STATUS[t["status"]],"Frist":BUCKET[due_bucket(t,today)]} for t in rows],hide_index=True)
    if mode=="Werkstattübersicht":
        a=active(tasks);v=availability();cols=st.columns(4)
        for col,label,value in zip(cols,["Offene Aufträge","Heute / überfällig","Nicht verfügbar gemeldet","Status unbekannt"],[len(a),len(attention(tasks,today)),v["unavailable"],v["unknown"]]):col.metric(label,value)
        left,right=st.columns([3,2],gap="large")
        with left:
            st.subheader("Was braucht Aufmerksamkeit?");table(attention(tasks,today))
            st.subheader("Auftragsübersicht")
            status=st.multiselect("Auftragsstatus",list(STATUS),default=["open","waiting"],format_func=lambda x:STATUS[x])
            table(sorted([t for t in tasks if t["status"] in status],key=lambda t:(t["due"],t["id"])))
        with right:
            st.subheader("Gerätebestand")
            for d in DEVICES:
                info=next(x for x in ASSETS if x["asset"]==d["asset"])
                with st.container(border=True):
                    st.write("**"+d["model"]+"** · "+d["asset"]);st.write(AVAIL[info["availability"]]);st.caption(info["status_date"]+" · "+info["status_ref"])
            st.caption("Gemeldete Verfügbarkeit ist keine Betriebsfreigabe.")
        left,right=st.columns(2,gap="large")
        with left:
            st.subheader("Terminkalender");days=st.select_slider("Vorschau",options=[7,14,30,90],value=30);table(inspections(tasks,today,days))
            st.caption("Fiktive Koordinationstermine, keine berechneten gesetzlichen Prüffristen.")
        with right:
            st.subheader("Wiederkehrende Meldungen")
            for p in patterns(today):
                with st.container(border=True):
                    st.write(f'**{p["category"]}** · {p["asset"]}');st.metric("Meldungen in 30 Tagen",p["count"]);st.caption("Belege: "+", ".join(p["event_ids"]))
            if not patterns(today):st.info("Keine wiederkehrenden Meldungen im Zeitraum.")
            st.caption("Keine Fehlerursache oder Prognose.")
    else:
        cols=st.columns(4)
        for col,label,value in zip(cols,["Teammitglieder","Aktive Aufträge","Nicht zugeteilt","Wartet auf Rückmeldung"],[len(TEAM),len(active(tasks)),len(unassigned(tasks)),sum(t["status"]=="waiting" for t in active(tasks))]):col.metric(label,value)
        st.subheader("Wer übernimmt was?")
        cols=st.columns(2)
        for i,p in enumerate(workload(tasks)):
            with cols[i%2]:
                with st.container(border=True):
                    st.markdown("### "+p["name"]);st.caption(p["role"]+" · "+p["shift"]);st.write(p["coverage"]);st.write(f'**{p["open"]}** aktive Aufträge · {p["waiting"]} warten')
                    table([t for t in active(tasks) if t["owner"]==p["id"]])
        st.caption("Auftragszahlen dienen der Koordination, nicht der Leistungsbewertung.")
        st.subheader("Gemeinsame Aufgabenverteilung");table(unassigned(tasks))
        active_ids=[t["id"] for t in active(tasks)]
        if active_ids:
            task=st.selectbox("Auftrag",active_ids,format_func=lambda x:x+" · "+next(t["title"] for t in tasks if t["id"]==x))
            owner=st.selectbox("Zuständigkeit (Entwurf)",[None]+list(people),format_func=lambda x:people.get(x,"Nicht zugeteilt"))
            if st.button("Zuständigkeit im Demo-Entwurf ändern",type="primary"):
                st.session_state[key]=assign(tasks,task,owner);st.rerun()
        st.subheader("Schichtübergabe")
        who=st.selectbox("Übergabe für",["all"]+list(people),format_func=lambda x:"Gesamtes Team" if x=="all" else people[x])
        draft=handover(tasks,today,None if who=="all" else who)
        st.code(draft,language=None);st.download_button("Übergabeentwurf speichern",draft,"synthetische-uebergabe.txt",mime="text/plain")
        if st.button("Demo-Zuteilungen zurücksetzen"):
            st.session_state[key]=[dict(t) for t in TASKS];st.rerun()
        st.caption("Nur diese Sitzung. Keine Benachrichtigung, keine produktive Aufgabenverteilung.")
