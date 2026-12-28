"""Tests hors réseau : toutes les dates sont injectées, aucun ordre réel."""
import json
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from src.data import market_data_end,sha256
from src.live_signal import market_clock,forecast_status,preview,position_action
from src.strategy import config

def snapshot(tmp_path,dates):
    frame=pd.DataFrame({'Date':dates,'TLT_Adj_Close':[100.]*len(dates),'TLT_return':[.001]*len(dates)})
    csv=tmp_path/'series_synchronisees.csv';frame.to_csv(csv,index=False)
    (tmp_path/'qualite.json').write_text(json.dumps({'status':'validated','outputs':{'series_synchronisees.csv':sha256(csv)}}))
    return tmp_path

def test_monday_before_open_and_christmas():
    m=market_clock("2026-12-28T08:00:00Z")
    assert m['execution_date']=='2026-12-28'
    assert m['required_date']=='2026-12-24'
    assert m['opening']==pd.Timestamp("2026-12-28T14:30:00Z")

def test_after_open_wait_for_next_close(tmp_path):
    report=snapshot(tmp_path,['2026-12-24'])
    status=forecast_status(report,"2026-12-28T15:00:00Z")
    assert status['execution_date']=='2026-12-29'
    assert status['required_date']=='2026-12-28'
    assert not status['ready']
    assert not preview(report,'Direction',dict(cash=100000,shares=0),"2026-12-28T15:00:00Z",
                       forecaster=lambda _: (_ for _ in ()).throw(AssertionError('No forecast expected')))['ready']

def test_after_close_ready(tmp_path):
    report=snapshot(tmp_path,['2026-12-24','2026-12-28'])
    result=preview(report,'Filtre risque',dict(cash=100000,shares=0),"2026-12-28T21:35:00Z",
                   forecaster=lambda _: (.003,.01,.017,.02))
    assert result['execution_date']=='2026-12-29'
    assert result['ready'] and result['order']=='BUY'
    assert result['target_weight']>0
    stale=snapshot(tmp_path,['2026-12-24'])
    assert not forecast_status(stale,"2026-12-28T21:35:00Z")['ready']

def test_pending_signal_visible_without_network():
    state_path=Path(__file__).resolve().parents[1]/'reports/D08/prospectif/state.json'
    state=json.loads(state_path.read_text())
    # test using realistic frozen record rather than altering the persistent journal
    state['pending']={'execution_date':'2026-12-28','signal_date':'2026-12-24','mean_forecast':.00027868,
        'volatility':.0069,'VaR95':.011,'ES95':.014,'target_weight':0.,'reason':'Avantage prévu insuffisant après coûts'}
    state.update(cash=100000,shares=0)
    result=preview(None,'Filtre risque',state,"2026-12-28T08:00:00Z")
    assert result['ready'] and result['order']=='HOLD' and result['target_weight']==0

def test_end_exclusive_today_after_close_buffer():
    assert str(market_data_end("2026-12-28T20:30:00Z"))=='2026-12-28'
    assert str(market_data_end("2026-12-28T21:10:00Z"))=='2026-12-28'
    assert str(market_data_end("2026-12-28T21:35:00Z"))=='2026-12-29'
    assert str(market_data_end("2026-12-25T23:00:00Z"))=='2026-12-25'

def test_position_action():
    assert position_action(100000,0,100,0)[0]=='HOLD'
    assert position_action(100000,0,100,1)[0]=='BUY'
    assert position_action(50000,500,100,0)[0]=='SELL'

def test_live_cards_show_monday_signal():
    from streamlit.testing.v1 import AppTest
    from src import live_signal
    root=Path(__file__).resolve().parents[1]
    frozen=root/'reports/D02/20261226T200300Z-26b27ad1'
    original=live_signal.market_clock
    with patch('src.data.latest_live_report',return_value=frozen), patch('src.live_signal.market_clock',side_effect=lambda now=None:original(now or "2026-12-28T08:00:00Z")):
        app=AppTest.from_file(str(root/'app.py'),default_timeout=45).run()
        app.sidebar.radio[0].set_value('Trading Strategy').run()
        app.sidebar.radio[1].set_value('LIVE (actualisation)').run()
        assert not app.exception, str(app.exception)
        metrics=[(m.label,m.value) for m in app.metric]
        assert ('Prochaine ouverture NYSE','2026-12-28') in metrics
        assert ('Ordre indicatif (simulation)','HOLD') in metrics
        app.sidebar.radio[0].set_value('Paper Trading').run()
        assert not app.exception, str(app.exception)
        metrics=[(m.label,m.value) for m in app.metric]
        assert ('Séance visée','2026-12-28') in metrics
        assert ('Prochaine ouverture NYSE','2026-12-28') in metrics
        assert ('Ordre indicatif (simulation)','HOLD') in metrics

def test_paper_signal_not_backdated(tmp_path):
    from src.paper import process
    report=snapshot(tmp_path,['2026-12-24'])
    (tmp_path/'tlt_clean.csv').write_text("Date,Open,Close\n2026-12-24,100,100\n")
    paper=tmp_path/'paper'; paper.mkdir()
    state=dict(cash=100000,shares=0.,pending=dict(execution_date='2026-12-28',created_at_utc='2026-12-28T15:00:00Z',market_open_utc='2026-12-28T14:30:00Z'),last_settled=None,journal=[])
    (paper/'state.json').write_text(json.dumps(state))
    import pytest
    with pytest.raises(ValueError,match='avant ouverture'):
        process(report,now="2026-12-28T15:01:00Z",directory=paper)
