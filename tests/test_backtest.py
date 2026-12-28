import numpy as np
import pandas as pd
import pytest
from src.backtest import simulate,statistics
from src.strategy import config,target

def frame():
    dates=pd.to_datetime(['2025-01-02','2025-01-03','2025-01-06'])
    return pd.DataFrame({'signal_date':pd.to_datetime(['2024-12-31','2025-01-02','2025-01-03']),
        'mean_forecast':[.01,.01,-.01],'volatility':[.02,.02,.02],'VaR95':[.03,.03,.03],'ES95':[.04,.04,.04],
        'open_adj':[100.,110.,105.],'close_adj':[110.,105.,101.],'ma_signal':[True,True,False]},index=dates)
def test_long_cash_no_leverage_and_costs():
    j=simulate(frame(),'Direction')
    assert (j.cash>=0).all() and (j.shares>=0).all()
    assert j.exposure.between(0,1+1e-12).all()
    assert j.iloc[0].order=='BUY' and j.iloc[-1].order=='SELL'
    assert j.iloc[0].execution_price==pytest.approx(100.05)
    assert j.iloc[0].cash+j.iloc[0].shares*110==pytest.approx(j.iloc[0].equity)
    assert j.iloc[0].commission==pytest.approx(j.iloc[0].quantity*j.iloc[0].execution_price*.0005)
def test_cash_and_double_costs():
    f=frame();a=simulate(f,'Cash');assert (a.equity==100000).all()
    assert simulate(f,'Buy & Hold',cost_multiplier=2).equity.iloc[-1]<simulate(f,'Buy & Hold').equity.iloc[-1]
def test_date_leakage_and_risk_sizing():
    f=frame();a=simulate(f,'Filtre risque')
    assert a.target_weight.iloc[0]==pytest.approx(.4)
    f.loc[f.index[0],'signal_date']=f.index[0]
    with pytest.raises(ValueError):simulate(f,'Direction')
def test_future_prices_cannot_change_past_signal_or_order():
    f=frame();a=simulate(f,'Filtre risque')
    f.loc[f.index[-1],['open_adj','close_adj']]=[120,400]
    b=simulate(f,'Filtre risque')
    pd.testing.assert_frame_equal(a.iloc[:-1],b.iloc[:-1])
def test_signal_threshold():
    cfg=config();assert target(.0019,.01,.02,'Direction',cfg)[0]==0
    assert target(.0021,.01,.02,'Direction',cfg)[0]==1
    assert target(.0021,.01,.02,'Direction',cfg,2)[0]==0
