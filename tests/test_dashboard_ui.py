"""User-facing regression tests for the finance-style dashboard."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP=Path(__file__).resolve().parents[1]/'app.py'

def test_market_watchlist_and_period():
    app=AppTest.from_file(str(APP),default_timeout=45).run()
    app.sidebar.radio[0].set_value("Market Data").run()
    app.button(key='watch_SPY').click().run()
    assert not app.exception
    assert app.selectbox(key='market_ticker').value=='SPY'
    app.radio(key='market_range').set_value('3 mois').run()
    assert not app.exception
    assert any(m.label=='SPY • Prix ajusté' for m in app.metric)
    assert len(app.get('vega_lite_chart'))>=5
    app.radio(key='market_range').set_value('Tout').run()
    assert not app.exception
    app.radio(key='market_range').set_value('Personnalisé').run()
    assert not app.exception and len(app.date_input)==1

def test_area_line_candlestick_and_indicator():
    app=AppTest.from_file(str(APP),default_timeout=45).run()
    app.sidebar.radio[0].set_value("Market Data").run()
    app.selectbox(key='market_price_type').set_value('Ajusté')
    app.checkbox(key='market_ma').set_value(True)
    app.selectbox(key='market_chart_kind').set_value('Courbe').run()
    assert not app.exception
    app.selectbox(key='market_chart_kind').set_value('Chandeliers').run()
    assert not app.exception
    assert app.selectbox(key='market_price_type').disabled
    app.selectbox(key='market_chart_kind').set_value('Aire').run()
    assert not app.exception
    assert not app.selectbox(key='market_price_type').disabled

def test_model_and_backtest_filters():
    app=AppTest.from_file(str(APP),default_timeout=45).run()
    app.sidebar.radio[0].set_value("Market Data").run()
    app.sidebar.radio[0].set_value('Model Laboratory').run()
    app.selectbox[0].set_value('Validation 2023–2024').run()
    assert not app.exception
    app.sidebar.radio[0].set_value('Backtesting').run()
    next(r for r in app.radio if r.label=='Coûts par côté').set_value('0,20 %').run()
    assert not app.exception
    app.multiselect[0].set_value(['Cash']).run()
    assert not app.exception
    app.multiselect[0].set_value([]).run()
    assert not app.exception
    app.button(key='watch_TLT').click().run()
    assert not app.exception
    assert app.sidebar.radio[0].value=='Market Data'
    assert app.selectbox(key='market_ticker').value=='TLT'
