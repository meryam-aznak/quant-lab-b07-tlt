"""Tests isolés : aucune séance synthétique n'est écrite dans le dépôt."""
from pathlib import Path
import json
from unittest.mock import patch
import pandas as pd
import pytest

from src.paper_daily import audit_state, daily_action, verify_snapshot

ROOT = Path(__file__).resolve().parents[1]
CANON = "20261226T200300Z-26b27ad1"


def test_frozen_live_snapshot_hashes():
    report, prov = verify_snapshot(CANON, root=ROOT)
    assert prov["last_expected_session"] == "2026-12-24"
    assert (report / "tlt_clean.csv").exists()


def test_daily_waits_before_and_after_market_close():
    state = {"journal": [], "pending": {"execution_date": "2026-12-28"}}
    assert daily_action(state, "2026-12-28T08:00:00Z") == "wait_close"
    assert daily_action(state, "2026-12-28T21:10:00Z") == "wait_close"
    assert daily_action(state, "2026-12-28T21:35:00Z") == "acquire"


def test_no_extra_acquisition_after_five_verified_sessions():
    assert daily_action({"journal": [{}] * 5, "pending": None}, "2027-01-04T22:00:00Z") == "complete"


def test_verify_actual_current_state():
    state = json.loads((ROOT / "reports/D08/prospectif/state.json").read_text())
    status = audit_state(state, root=ROOT)
    assert status["verified_sessions"] == len(state["journal"])
    assert status["remaining_sessions"] == max(0, 5 - len(state["journal"]))
    assert status["complete"] == (len(state["journal"]) >= 5)


def test_five_distinct_verified_sessions_and_duplicate_rejection(tmp_path):
    # Test purement synthétique, sans écriture dans reports/D08.
    days = ["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-04"]
    pd.DataFrame({"Date": days, "Open": [100.] * 5, "Close": [101.] * 5}).to_csv(tmp_path / "tlt_clean.csv", index=False)
    rows = [dict(execution_date=d, observed_at_utc=d+"T23:00:00Z", snapshot_execution=d,
                 open_raw=100., close_raw=101., cash=100000., shares=0., equity=100000.) for d in days]
    state = dict(journal=rows, pending=None, last_settled=days[-1], cash=100000., shares=0.)
    with patch("src.paper_daily.validate_signal", side_effect=lambda row, **_: pd.Timestamp(row["execution_date"]+"T21:00:00Z")), \
         patch("src.paper_daily.verify_snapshot", side_effect=lambda name, **_: (tmp_path, {"acquired_at_utc": name+"T22:00:00Z"})):
        status = audit_state(state)
        assert status["complete"] and status["verified_sessions"] == 5
        state["journal"].append(rows[-1])
        with pytest.raises(ValueError, match="dupliquées"):
            audit_state(state)


def test_reject_unverified_settlement_before_close(tmp_path):
    state = dict(journal=[dict(execution_date="2026-12-28", observed_at_utc="2026-12-28T20:00:00Z")],
                 pending=None, last_settled="2026-12-28", cash=100000., shares=0.)
    with patch("src.paper_daily.validate_signal", return_value=pd.Timestamp("2026-12-28T21:00:00Z")):
        with pytest.raises(ValueError, match="antérieur à la clôture"):
            audit_state(state)
