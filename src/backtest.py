"""Exécution à l'ouverture suivante, prix ajustés cohérents, unités fractionnaires."""
from pathlib import Path
import numpy as np
import pandas as pd
from src.strategy import config,target
from src.execution import execute

STRATEGIES=['Direction','Filtre risque','Buy & Hold','Cash','Moyenne mobile']

def simulate(frame,strategy,cfg=None,cost_multiplier=1,initial=None):
    cfg=config() if cfg is None else cfg
    fee,slip=cfg['fee']*cost_multiplier,cfg['slippage']*cost_multiplier
    if frame.empty: raise ValueError('Aucune séance')
    if not frame.index.is_unique or not frame.index.is_monotonic_increasing: raise ValueError('Calendrier invalide')
    cash,shares=(cfg['capital'],0.) if initial is None else initial
    prev_equity=cash+shares*float(frame.iloc[0].open_adj) if initial is not None else cfg['capital']
    peak=prev_equity; rows=[]
    for date,r in frame.iterrows():
        if pd.Timestamp(r.signal_date)>=pd.Timestamp(date): raise ValueError('Signal non antérieur')
        o,c=float(r.open_adj),float(r.close_adj)
        if not np.isfinite([o,c]).all() or min(o,c)<=0: raise ValueError('Prix invalide')
        previous_equity=prev_equity; account=cash+shares*o; current=shares*o
        mean=r.mean_forecast if strategy!='Moyenne mobile' else (1. if r.ma_signal else 0.)
        w,reason=target(mean,r.volatility,r.VaR95,strategy,cfg,cost_multiplier)
        if strategy=='Buy & Hold' and shares>0: w=current/account
        order=execute(cash,shares,o,w,fee,slip)
        cash,shares,qty,execution,commission=order['cash'],order['shares'],order['quantity'],order['execution'],order['commission']
        value=cash+shares*c; peak=max(peak,value); prev_equity=value
        rows.append(dict(Date=date,signal_date=r.signal_date,strategy=strategy,cost_multiplier=cost_multiplier,
            mean_forecast=r.mean_forecast,volatility=r.volatility,VaR95=r.VaR95,ES95=r.ES95,target_weight=w,
            reason=reason,order='BUY' if qty>0 else 'SELL' if qty<0 else 'HOLD',quantity=qty,
            open_adj=o,close_adj=c,execution_price=execution if qty else np.nan,commission=commission,
            slippage_cost=abs(qty)*o*slip,turnover=abs(qty)*o/account,cash=cash,shares=shares,equity=value,
            exposure=shares*c/value,portfolio_return=value/previous_equity-1,drawdown=value/peak-1))
    return pd.DataFrame(rows).set_index('Date')

def statistics(j,cfg=None):
    cfg=config() if cfg is None else cfg
    r=j.portfolio_return; n=len(r); std=r.std(ddof=1); losses=-r
    q=float(losses.quantile(.95)); tail=losses[losses>=q]
    return dict(sessions=n,capital_final=j.equity.iloc[-1],net_return=j.equity.iloc[-1]/cfg['capital']-1,
        annual_return=(j.equity.iloc[-1]/cfg['capital'])**(252/n)-1,
        annual_vol=std*np.sqrt(252),sharpe=(r.mean()-cfg['risk_free']/252)/std*np.sqrt(252) if std>0 else np.nan,
        max_drawdown=j.drawdown.min(),turnover=j.turnover.sum(),fees=j.commission.sum(),slippage=j.slippage_cost.sum(),
        trades=int((j.order!='HOLD').sum()),mean_exposure=j.exposure.mean(),worst_day=r.min(),
        empirical_VaR95=q,empirical_ES95=tail.mean())
