"""D08: suivi répétable en conditions réelles, sans rétrodatage ni données inventées.

Commande : python -m src.paper_daily
Contrôle local hors réseau : python -m src.paper_daily --status
Le moteur paper.py conserve le signal en attente et règle après la clôture.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.data import ROOT, DAILY_CLOSE_DELAY_MINUTES, latest_live_report, run, sha256
from src.live_signal import market_clock
from src.paper import PAPER, process, session_schedule, write_json
from src.strategy import config, target

REQUIRED_SESSIONS = 5


def stamp(value):
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        raise ValueError("Horodatage sans fuseau")
    return ts.tz_convert("UTC")


def read_state(directory=PAPER):
    path = Path(directory) / "state.json"
    if not path.is_file():
        raise FileNotFoundError("state.json absent : conserver l'état prospectif initial.")
    return json.loads(path.read_text(encoding="utf-8"))


def verify_snapshot(snapshot, *, root=ROOT):
    """Contrôler provenance réelle déclarée, fichiers bruts et données nettoyées."""
    root = Path(root)
    name = str(snapshot)
    if Path(name).name != name or name in (".", ".."):
        raise ValueError("Identifiant de snapshot invalide")
    report = root / "reports/D02" / name
    raw = root / "data/snapshots" / name
    quality = json.loads((report / "qualite.json").read_text(encoding="utf-8"))
    provenance = json.loads((raw / "provenance.json").read_text(encoding="utf-8"))
    if quality["status"] != "validated" or quality["source"]["mode"] != "update" or provenance["mode"] != "update":
        raise ValueError(f"Snapshot LIVE non validé : {name}")
    if provenance["snapshot"] != name or quality["source"]["snapshot"] != name:
        raise ValueError(f"Identifiant incohérent : {name}")
    for ticker in ("TLT", "SPY"):
        entry = provenance["files"][ticker]
        if entry["path"] != f"{ticker.lower()}.csv" or sha256(raw / entry["path"]) != entry["sha256"]:
            raise ValueError(f"Empreinte brute incohérente : {name}/{ticker}")
    for filename in ("series_synchronisees.csv", "tlt_clean.csv", "spy_clean.csv"):
        if sha256(report / filename) != quality["outputs"][filename]:
            raise ValueError(f"Empreinte nettoyée incohérente : {name}/{filename}")
    return report, provenance


def validate_signal(signal, *, root=ROOT, cfg=None):
    cfg = config() if cfg is None else cfg
    if signal["version"] != cfg["version"] or signal["mode"] != "PROSPECTIF":
        raise ValueError("Version ou mode du signal invalide")
    due = pd.Timestamp(signal["execution_date"])
    if due <= pd.Timestamp(cfg["created_at_utc"]):
        raise ValueError("Séance antérieure au gel")
    scheduled = session_schedule(due)
    if due not in scheduled.index:
        raise ValueError("Date d'exécution non ouvrée")
    opening = scheduled.loc[due, "market_open"]
    closing = scheduled.loc[due, "market_close"]
    created = stamp(signal["created_at_utc"])
    if stamp(signal["market_open_utc"]) != opening or created >= opening:
        raise ValueError("Signal non sauvegardé avant l'ouverture")
    # Le signal doit être enregistré après la clôture précédente.
    clock = market_clock(created)
    if clock["execution_date"] != signal["execution_date"] or clock["required_date"] != signal["signal_date"] or created < clock["required_close"]:
        raise ValueError("Clôture et date de signal incohérentes")
    if created.date() < pd.Timestamp(cfg["created_at_utc"]).date():
        raise ValueError("Signal enregistré avant le gel")
    report, prov = verify_snapshot(signal["snapshot_signal"], root=root)
    if stamp(prov["acquired_at_utc"]) > created:
        raise ValueError("Snapshot acquis après la création du signal")
    if prov["last_expected_session"] != signal["signal_date"]:
        raise ValueError("La dernière clôture du snapshot ne correspond pas au signal")
    if sha256(report / "series_synchronisees.csv") != signal["signal_sha256"]:
        raise ValueError("Empreinte du signal incohérente")
    weight, reason = target(signal["mean_forecast"], signal["volatility"], signal["VaR95"], "Filtre risque", cfg)
    if abs(weight - float(signal["target_weight"])) > 1e-10 or reason != signal["reason"]:
        raise ValueError("Signal incompatible avec la règle gelée")
    if not 0 <= float(signal["target_weight"]) <= 1:
        raise ValueError("Exposition hors intervalle [0, 1]")
    return closing


def audit_state(state, *, root=ROOT, cfg=None):
    """Compter uniquement les séances réelles avec preuves locales cohérentes."""
    cfg = config() if cfg is None else cfg
    days = []
    for row in state["journal"]:
        closing = validate_signal(row, root=root, cfg=cfg)
        if stamp(row["observed_at_utc"]) < closing:
            raise ValueError("Règlement antérieur à la clôture")
        report, prov = verify_snapshot(row["snapshot_execution"], root=root)
        if not closing <= stamp(prov["acquired_at_utc"]) <= stamp(row["observed_at_utc"]):
            raise ValueError("Acquisition des prix non cohérente avec la clôture")
        prices = pd.read_csv(report / "tlt_clean.csv", parse_dates=["Date"]).set_index("Date")
        day = pd.Timestamp(row["execution_date"])
        if day not in prices.index:
            raise ValueError("Séance absente du snapshot d'exécution")
        observed = prices.loc[day]
        for field, col in (("open_raw", "Open"), ("close_raw", "Close")):
            if abs(float(row[field]) - float(observed[col])) > 1e-8:
                raise ValueError("Prix d'exécution non concordant avec le snapshot")
        if float(row["cash"]) < -1e-8 or float(row["shares"]) < -1e-8:
            raise ValueError("Short ou solde négatif")
        if abs(float(row["equity"]) - (float(row["cash"]) + float(row["shares"]) * float(row["close_raw"]))) > 1e-6:
            raise ValueError("Capital non concordant")
        days.append(row["execution_date"])
    if days != sorted(set(days)):
        raise ValueError("Séances dupliquées ou non triées")
    if state["last_settled"] != (days[-1] if days else None):
        raise ValueError("Dernière séance réglée incohérente")
    if state["pending"]:
        validate_signal(state["pending"], root=root, cfg=cfg)
        if days and state["pending"]["execution_date"] <= days[-1]:
            raise ValueError("Signal en attente déjà réglé")
    return {
        "strategy_version": cfg["version"],
        "required_sessions": REQUIRED_SESSIONS,
        "verified_sessions": len(days),
        "remaining_sessions": max(0, REQUIRED_SESSIONS - len(days)),
        "complete": len(days) >= REQUIRED_SESSIONS,
        "session_dates": days,
        "pending_execution_date": state["pending"]["execution_date"] if state["pending"] else None,
        "cash": state["cash"],
        "shares": state["shares"],
    }


def daily_action(state, now):
    """Aucun réseau si le signal est déjà prêt ou la séance non clôturée."""
    now = stamp(now)
    if len(state["journal"]) >= REQUIRED_SESSIONS:
        return "complete"
    pending = state["pending"]
    if pending:
        closing = session_schedule(pending["execution_date"]).iloc[0].market_close
        if now < closing + pd.Timedelta(minutes=DAILY_CLOSE_DELAY_MINUTES):
            return "wait_close"
        return "acquire"
    clock = market_clock(now)
    if now < clock["required_close"] + pd.Timedelta(minutes=DAILY_CLOSE_DELAY_MINUTES):
        return "wait_close"
    return "acquire"


def run_daily(*, status_only=False):
    state = read_state()
    status = audit_state(state)
    if status_only:
        print(json.dumps(status, indent=2, ensure_ascii=False))
        return status
    action = daily_action(state, datetime.now(timezone.utc))
    if action == "acquire":
        report = latest_live_report()
        if report is None:
            report = run(argparse.Namespace(mode="update"))
        verify_snapshot(report.name)
        state = process(report)
        status = audit_state(state)
    # Le fichier de preuve est synthétique, calculé du journal, jamais un ordre ajouté.
    path = PAPER / "status.json"
    if not path.exists() or json.loads(path.read_text(encoding="utf-8")) != status:
        write_json(path, status)
    print(json.dumps(status, indent=2, ensure_ascii=False))
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="D08 : suivi prospectif virtuel vérifié")
    parser.add_argument("--status", action="store_true", help="Audit local seul, sans acquisition ni modification")
    args = parser.parse_args()
    run_daily(status_only=args.status)
