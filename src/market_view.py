"""Market Data — interface D02 uniquement (les autres livrables restent inchangés)."""
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
import json

import pandas as pd
import streamlit as st

from src.data import ROOT, run, market_today, expected_market_sessions, latest_live_report

st.set_page_config(page_title="Market Data | Quant Lab B07", layout="wide")
st.title("Market Data")
st.caption("Quant Lab B07 · TLT / SPY · D02 — Données et audit")
mode = st.radio("Source des données", ["Actualisation LIVE", "Snapshot existant (DEMO)", "Importer des CSV", "Yahoo Finance (période libre)"],
                horizontal=True)
params = {}
ready = True
if mode == "Actualisation LIVE":
    params = {"mode":"update"}
    try:
        sessions = expected_market_sessions()
        ready = bool(sessions)
        if sessions:
            st.caption(f"Dernière séance attendue : {sessions[-1]} · Aujourd'hui (New York) : {market_today()}")
        latest = latest_live_report()
        if latest:
            st.success("Un dataset LIVE à jour est disponible.")
            if "d02_report" not in st.session_state:
                st.session_state["d02_report"] = str(latest)
        else:
            st.warning("Pas encore de dataset LIVE validé à la date attendue. Actualisez les données.")
    except Exception as exc:
        ready = False
        st.error(f"Calendrier indisponible : {exc}")
elif mode == "Snapshot existant (DEMO)":
    snapshots = sorted((ROOT/"data"/"snapshots").glob("*"), reverse=True)
    snapshots = [p for p in snapshots if (p/"tlt.csv").is_file() and (p/"spy.csv").is_file()]
    if snapshots:
        chosen = st.selectbox("Snapshot", snapshots, format_func=lambda p: p.name)
        params = {"mode":"snapshot", "snapshot":str(chosen)}
    else:
        ready = False
        st.warning("Aucun snapshot disponible.")
elif mode == "Importer des CSV":
    a,b = st.columns(2)
    tlt = a.file_uploader("TLT — CSV",type=["csv"])
    spy = b.file_uploader("SPY — CSV",type=["csv"])
    ready = tlt is not None and spy is not None
    params = {"mode":"import"}
else:
    a,b = st.columns(2)
    start = a.date_input("Début inclus",value=pd.Timestamp("2018-01-01").date())
    end = b.date_input("Fin exclue",value=market_today())
    ready = start < end
    params = {"mode":"download","start":str(start),"end":str(end)}
    if not ready:
        st.warning("La fin doit être postérieure au début.")

if st.button("Actualiser jusqu’à hier" if mode == "Actualisation LIVE" else "Auditer et préparer les données",type="primary",disabled=not ready):
    st.session_state.pop("d02_report",None)
    try:
        with st.spinner("Contrôles et prétraitement en cours…"):
            args = {"start":None,"end":None,**params}
            if mode == "Importer des CSV":
                with TemporaryDirectory() as tmp:
                    paths = {t:Path(tmp)/f"{t.lower()}.csv" for t in ("TLT","SPY")}
                    paths["TLT"].write_bytes(tlt.getvalue())
                    paths["SPY"].write_bytes(spy.getvalue())
                    report = run(Namespace(**args,import_paths=paths))
            else:
                report = run(Namespace(**args))
        st.session_state["d02_report"] = str(report)
    except Exception as exc:
        st.error(f"Acquisition ou traitement impossible : {exc}")

if "d02_report" not in st.session_state:
    st.info("Choisissez une source et lancez l'audit. Aucun snapshot historique ne sera modifié.")
    st.stop()

report = Path(st.session_state["d02_report"])
quality = json.loads((report/"qualite.json").read_text(encoding="utf-8"))
st.subheader("Qualité des données — avant / après")
st.caption(f"Rapport : {report.name} · Source : {quality['source'].get('snapshot','—')}")
status = quality["status"]
is_current_live = False
if quality["source"].get("mode") == "update":
    try:
        is_current_live = quality["source"].get("expected_sessions") == expected_market_sessions()
    except Exception:
        pass
    if not is_current_live:
        st.warning("Ce rapport LIVE est périmé ou non vérifiable. Actualisez avant tout recalcul.")
elif mode == "Actualisation LIVE":
    st.warning("Le rapport affiché est historique, pas un dataset LIVE. Lancez l’actualisation.")
if status == "validated":
    st.success("Données validées. Aucun blocage détecté.")
elif status == "review":
    st.warning("Données préparées; alertes à examiner avant entraînement.")
else:
    st.error("Préparation bloquée : corriger les données à la source et relancer l'audit.")
rows = []
for ticker, info in quality["tickers"].items():
    if "schema_error" in info:
        st.error(f"{ticker} : {info['schema_error']}")
        continue
    for stage, label in [("before","Avant"),("after","Après")]:
        rows.append({"Actif":ticker,"Étape":label,"Observations":info[stage]["rows"],
                     "Lignes signalées":info[stage]["flagged_rows"],**info[stage]["issue_counts"]})
    st.write(f"**{ticker}** — doublons identiques supprimés : {info['actions']['identical_duplicates_removed']}; "
             f"tri nécessaire : {'oui' if info['actions']['chronological_sort_needed'] else 'non'}.")
if rows:
    st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
for reason in quality["blockers"]:
    st.error(reason)
for reason in quality["warnings"]:
    st.warning(reason)
sync = quality["synchronisation"]
if sync:
    a,b,c = st.columns(3)
    a.metric("Séances communes",sync["common_sessions"])
    b.metric("TLT seules",sync["only_tlt"])
    c.metric("SPY seules",sync["only_spy"])
st.caption(quality["calendar_limitation"])
with st.expander("Provenance et détail de l'audit"):
    st.json(quality)
    for name in ("anomalies_avant.csv","anomalies_apres.csv","doublons_supprimes.csv","qualite.json","rapport_nettoyage.md"):
        st.download_button(name,(report/name).read_bytes(),file_name=name,key=name)

if status != "blocked":
    st.subheader("Prix, volumes et rendements")
    merged = pd.read_csv(report/"series_synchronisees.csv",parse_dates=["Date"]).set_index("Date")
    ticker = st.selectbox("Actif à visualiser",["TLT","SPY"])
    data = pd.read_csv(report/f"{ticker.lower()}_clean.csv",parse_dates=["Date"]).set_index("Date")
    c1,c2,c3 = st.columns(3)
    c1.write("Prix ajusté (USD)")
    c1.line_chart(data["Adj Close"])
    c2.write("Volume")
    c2.bar_chart(data["Volume"])
    c3.write("Rendements (en %)")
    c3.line_chart(100*merged[ticker+"_return"])
    st.image(str(report/"coherence.png"))
    st.dataframe(merged.tail(20),use_container_width=True)
    st.download_button("Exporter les séries synchronisées",(report/"series_synchronisees.csv").read_bytes(),
                       file_name="series_synchronisees.csv",disabled=status=="review",
                       help="En cas d'alerte, examiner les données dans le rapport local avant utilisation.")

# Recalcul facultatif des livrables déjà développés, sur le même snapshot.
if status == "validated" and is_current_live:
    st.subheader("Recalcul D03–D05")
    st.caption("Le recalcul utilise le même snapshot LIVE et conserve les résultats académiques gelés.")
    if st.button("Recalculer les modèles D03–D05"):
        try:
            from src.refresh import evaluate_report
            with st.spinner("Recalcul hors échantillon en cours — cela peut prendre plusieurs minutes."):
                evaluate_report(report)
            st.success("D03–D05 recalculés.")
        except Exception as exc:
            st.error(f"Recalcul incomplet : {exc}")
    model_root = ROOT/"reports"/"live"/report.name/"tuning"
    if (model_root/"execution.json").exists():
        st.success("Rapports des modèles disponibles pour cette acquisition.")
        for title, path in [
            ("D03 — Prévisions", model_root/"D03"/"previsions_test.csv"),
            ("D04 — Risque", model_root/"D04"/"previsions_risque.csv"),
            ("D05 — Machine Learning", model_root/"D05"/"previsions.csv")]:
            if path.exists():
                with st.expander(title):
                    st.dataframe(pd.read_csv(path).tail(20),use_container_width=True)
                    st.download_button(f"Exporter {title}",path.read_bytes(),file_name=path.name,key=title)

    st.subheader("Comparaison des hyperparamètres (validation uniquement)")
    for label,deliverable,metric in [("D03 — ARIMA, SARIMA, SARIMAX","D03","RMSE"),
                                     ("D04 — ARCH / GARCH","D04","QLIKE"),
                                     ("D05 — Ridge, Random Forest, MLP","D05","RMSE")]:
        path=model_root/deliverable/"hyperparametres.csv"
        if path.exists():
            with st.expander(label):
                candidate=pd.read_csv(path)
                if metric in candidate.columns:
                    candidate=candidate.sort_values(metric,na_position="last")
                st.dataframe(candidate,hide_index=True,use_container_width=True)
                st.download_button(f"Exporter les essais {deliverable}",path.read_bytes(),
                                   file_name=f"{deliverable}_hyperparametres.csv",key=f"grid_{deliverable}")
