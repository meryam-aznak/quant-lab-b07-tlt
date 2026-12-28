"""Vue prospective distincte du backtest: calendrier NYSE et décision simulée."""
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
from src.data import sha256
from src.strategy import config, target

def market_clock(now=None):
    now = pd.Timestamp(now if now is not None else datetime.now(timezone.utc))
    if now.tzinfo is None:
        raise ValueError("Horodatage UTC obligatoire")
    now=now.tz_convert("UTC")
    today=now.tz_convert("America/New_York").date()
    schedule=mcal.get_calendar("NYSE").schedule(
        start_date=pd.Timestamp(today)-pd.Timedelta(days=15),
        end_date=pd.Timestamp(today)+pd.Timedelta(days=20))
    upcoming=schedule[schedule.market_open>now]
    if upcoming.empty:
        raise RuntimeError("Calendrier NYSE indisponible")
    date=upcoming.index[0]
    previous=schedule[schedule.index<date].iloc[-1]
    previous_date=schedule[schedule.index<date].index[-1]
    return dict(now=now, today=str(today), execution_date=str(date.date()),
        opening=upcoming.iloc[0].market_open, required_date=str(previous_date.date()),
        required_close=previous.market_close)

def position_action(cash,shares,price,weight):
    total=float(cash)+float(shares)*float(price)
    if not np.isfinite(total) or total<=0:
        raise ValueError("Capital non valide")
    current=float(shares)*float(price)/total
    delta=float(weight)-current
    return ("BUY" if delta>1e-8 else "SELL" if delta<-1e-8 else "HOLD"), current

def validated_snapshot(report):
    report=Path(report)
    q=json.loads((report/'qualite.json').read_text(encoding='utf-8'))
    csv=report/'series_synchronisees.csv'
    if q['status']!='validated' or sha256(csv)!=q['outputs']['series_synchronisees.csv']:
        raise ValueError("Snapshot non validé")
    data=pd.read_csv(csv,parse_dates=['Date']).set_index('Date')
    if not data.index.is_monotonic_increasing or not data.index.is_unique or data.empty:
        raise ValueError("Dates non valides")
    return data

def forecast_status(report,now=None,state=None):
    """Return next not-yet-opened session; no fabricated future market observation."""
    market=market_clock(now)
    state=state or {}
    pending=state.get('pending')
    saved=pending if pending and pending.get('execution_date')==market['execution_date'] else None
    result=dict(market, saved=saved, snapshot_date=None, ready=False)
    # Saved forecasts retain their original timestamps, even if a later update fails.
    if saved:
        result.update(ready=True,snapshot_date=saved['signal_date'],reason="Signal sauvegardé avant ouverture")
        return result
    if report is None:
        result.update(reason="Actualisez les données LIVE après la dernière clôture requise.")
        return result
    try:
        data=validated_snapshot(report)
    except (OSError,KeyError,ValueError) as exc:
        result.update(reason=f"Snapshot indisponible ou non validé : {exc}")
        return result
    last=str(data.index.max().date())
    result['snapshot_date']=last
    if market['now']<market['required_close']:
        result['reason']=f"Séance {market['required_date']} non clôturée : signal non disponible."
    elif last!=market['required_date']:
        result['reason']=f"Données de la clôture {market['required_date']} attendues. Dernière séance disponible : {last}."
    else:
        result.update(ready=True,reason="Clôture requise disponible")
    return result

def preview(report,strategy,state,now=None,forecaster=None):
    """Non-persisted preview; it never creates a paper order or changes journal."""
    status=forecast_status(report,now,state)
    if not status['ready']:
        return status
    saved=status['saved']
    cfg=config()
    if saved:
        mean,sigma,var,es=(saved[k] for k in ('mean_forecast','volatility','VaR95','ES95'))
        data=None
    else:
        if forecaster is None:
            from src.paper import next_prediction
            forecaster=next_prediction
        data=validated_snapshot(report)
        mean,sigma,var,es=forecaster(data)
    if strategy=='Moyenne mobile':
        if data is None:
            # Use matching validated price history only; never infer MA from ARIMA.
            data=validated_snapshot(report)
            if str(data.index.max().date())!=status['required_date']:
                return dict(status,ready=False,reason="Historique de la moyenne mobile non disponible pour cette clôture.")
        adj=data.TLT_Adj_Close
        signal=bool(adj.iloc[-1]>adj.tail(20).mean())
        w,reason=target(1. if signal else 0.,sigma,var,strategy,cfg)
    elif saved and strategy=='Filtre risque':
        w,reason=saved['target_weight'],saved['reason']
    else:
        w,reason=target(mean,sigma,var,strategy,cfg)
    # Mark-to-last-close estimate only; exact execution quantity is determined at the next open.
    if state.get('shares',0)==0:
        order,current=('BUY' if w>1e-8 else 'HOLD'),0.
    else:
        try:
            prices=pd.read_csv(Path(report)/'tlt_clean.csv',parse_dates=['Date']).set_index('Date')
            mark=prices.loc[pd.Timestamp(status['required_date']),'Close']
            order,current=position_action(state['cash'],state['shares'],mark,w)
        except (OSError,KeyError,ValueError,TypeError):
            order,current='À DÉTERMINER',None
    return dict(status,strategy=strategy,mean_forecast=mean,volatility=sigma,VaR95=var,ES95=es,
                target_weight=w,reason=reason,order=order,current_weight=current)
