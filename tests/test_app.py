"""Smoke test des six vues DEMO avec les exports inclus."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
def test_all_demo_views():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=45).run()
    assert not app.exception
    for view in ['Model Laboratory','Risk Management','Trading Strategy','Backtesting','Paper Trading','Market Data']:
        app.sidebar.radio[0].set_value(view).run()
        assert not app.exception, str(app.exception)
