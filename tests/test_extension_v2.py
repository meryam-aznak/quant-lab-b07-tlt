import json
import numpy as np
import pandas as pd
import pytest
from pathlib import Path
from src.extension import OUT, FROZEN, ewma_variances, automatic_preview, forecast_champion, load_history
from src.execution import execute, corporate_actions
from src.data import ROOT
from streamlit.testing.v1 import AppTest

def test_ewma_causal():
    h=ewma_variances([1.,2.,3.],[4.,5.,6.])
    g=ewma_variances([1.,2.,3.],[4.,5.,600.])
    np.testing.assert_allclose(h,g)
    assert h[1]!=h[0]

def test_extension_selection_and_dates():
    c=json.loads((OUT/'configuration.json').read_text())
    r=pd.read_csv(OUT/'benchmark_rendement.csv')
    assert c['champion_validation']==r[r.split=='validation'].sort_values('RMSE').iloc[0].model
    f=pd.read_csv(OUT/'gradient_previsions.csv',parse_dates=['Date','signal_date'])
    assert (f.signal_date<f.Date).all() and f[f.split=='test'].Date.max()==pd.Timestamp('2026-10-30')
    assert len(f[f.split=='test'])==459
    risk=pd.read_csv(OUT/'benchmark_risque.csv')
    assert set(risk.model)=={'EWMA(0,94)','Variance constante','GARCH(1,1)'}
    assert c['risk_champion_validation']==risk[risk.split=='validation'].sort_values('QLIKE').iloc[0].model

def test_execution_no_short_and_actions():
    a=execute(100000,0,100,1,.0005,.0005)
    assert a['cash']>=0 and a['shares']>0
    b=execute(a['cash'],a['shares'],100,0,.0005,.0005)
    assert b['shares']==pytest.approx(0) and b['cash']<100000
    assert corporate_actions(100,10,.5,2)==(105.,20.)
    with pytest.raises(ValueError):corporate_actions(100,10,float('nan'),0)

def test_automatic_preview_wait():
    r=automatic_preview(None,{'cash':100000,'shares':0},now='2026-12-28T15:00:00Z')
    assert not r['ready']

def test_automatic_forecast_frozen():
    v=forecast_champion(load_history())
    assert np.isfinite([v['mean_forecast'],v['volatility'],v['VaR95'],v['ES95']]).all()

def test_new_home():
    a=AppTest.from_file(str(ROOT/'app.py'),default_timeout=60).run()
    assert not a.exception
    assert a.sidebar.radio[0].value=='Overview'
    assert any('WAIT' in x.value for x in a.markdown)
    next(r for r in a.radio if r.label=='Approche').set_value('Modèle prédictif automatique (indicatif)').run()
    assert not a.exception
