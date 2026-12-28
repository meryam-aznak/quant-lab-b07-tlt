"""Journal prospectif : signal sauvegardé avant l'ouverture, règlement après observation.
Le replay D08 est séparé et ne constitue pas une preuve prospective.
"""
import json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
from src.data import ROOT,latest_live_report,sha256
from src.strategy import config,target
from src.execution import execute
from src.mean_models import fit_model
from src.volatility import variance_path,next_variance
from src.risk import risk_limits

PAPER=ROOT/'reports/D08/prospectif'
FROZEN=ROOT/'reports/final'
HISTORY=ROOT/'reports/D02/20261226T200300Z-26b27ad1'

def session_schedule(date):
    return mcal.get_calendar('NYSE').schedule(start_date=date,end_date=pd.Timestamp(date)+pd.Timedelta(days=12))

def load_json(path): return json.loads(path.read_text(encoding='utf-8'))
def write_json(path,data):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8');tmp.replace(path)

def next_prediction(data):
    k=load_json(FROZEN/'D03/configuration.json')['selected']['ARIMA']
    risk=load_json(FROZEN/'D04/configuration.json')['selected']; p,q=risk['p'],risk['q']
    fixed=pd.read_csv(HISTORY/'series_synchronisees.csv',parse_dates=['Date']).set_index('Date')
    fixed['SPY_lag1']=fixed.SPY_return.shift(1); fixed=fixed.dropna()
    hist=fixed.loc[:'2024']; fitted=fit_model('ARIMA',hist,k)
    e=list(np.asarray(fitted.resid)); state=fitted
    params_table=pd.read_csv(FROZEN/'D04/parametres.csv')
    row=params_table[(params_table.split=='test')&(params_table.p==p)&(params_table.q==q)].iloc[0]
    params=[row.omega_pct2]+json.loads(row.alpha)+json.loads(row.beta)
    initial=max(float(np.var(e)),1e-8); h=list(variance_path(np.array(e),params,p,q,initial))
    if data.index.max() < fixed.index.max():
        raise ValueError('Snapshot antérieur à l’historique gelé : prévision prospective impossible.')
    # Preserve observed returns in frozen history; append only genuinely newer observations.
    observed=pd.concat([fixed.loc['2025':,'TLT_return'],data.loc[data.index>fixed.index.max(),'TLT_return']])
    for val in observed:
        pred=float(np.asarray(state.forecast(1))[0])
        h.append(next_variance(e,h,params,p,q,initial)); e.append(100*float(val)-pred)
        state=state.extend(np.array([100*float(val)]))
    mu=float(np.asarray(state.forecast(1))[0])/100
    sigma=np.sqrt(next_variance(e,h,params,p,q,initial))/100
    var,es=risk_limits(mu,sigma,.05)
    return mu,float(sigma),float(var),float(es)

def process(report=None,now=None,directory=PAPER):
    cfg=config(); now=pd.Timestamp(now or datetime.now(timezone.utc))
    if now.tzinfo is None: raise ValueError('Horodatage UTC obligatoire')
    report=Path(report or latest_live_report() or HISTORY)
    quality=load_json(report/'qualite.json'); csv=report/'series_synchronisees.csv'
    if quality['status']!='validated' or sha256(csv)!=quality['outputs']['series_synchronisees.csv']:
        raise ValueError('Snapshot non validé')
    data=pd.read_csv(csv,parse_dates=['Date']).set_index('Date')
    prices=pd.read_csv(report/'tlt_clean.csv',parse_dates=['Date']).set_index('Date')
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    statefile=directory/'state.json'
    state=load_json(statefile) if statefile.exists() else dict(cash=cfg['capital'],shares=0.,pending=None,last_settled=None,journal=[])
    pending=state['pending']
    if pending:
        scheduled=session_schedule(pending['execution_date'])
        due=pd.Timestamp(pending['execution_date'])
        if (due not in scheduled.index or
            pd.Timestamp(pending['created_at_utc'])>=scheduled.loc[due,'market_open'] or
            pd.Timestamp(pending['market_open_utc'])!=scheduled.loc[due,'market_open']):
            raise ValueError('Signal prospectif non horodaté avant ouverture.')
    if pending and pd.Timestamp(pending['execution_date']) in prices.index:
        day=pd.Timestamp(pending['execution_date'])
        if now<session_schedule(day).iloc[0].market_close: raise RuntimeError('Clôture non observée')
        row=prices.loc[day]; o,c=float(row.Open),float(row.Close)
        fee,slip=cfg['fee'],cfg['slippage'];cash,shares=state['cash'],state['shares']; value=cash+shares*o
        order=execute(cash,shares,o,pending['target_weight'],fee,slip)
        cash,shares,qty,execution,commission=order['cash'],order['shares'],order['quantity'],order['execution'],order['commission']
        state.update(cash=max(0.,cash),shares=max(0.,shares),pending=None,last_settled=str(day.date()))
        state['journal'].append(dict(**pending,observed_at_utc=now.isoformat(),snapshot_execution=report.name,order='BUY' if qty>1e-9 else 'SELL' if qty<-1e-9 else 'HOLD',quantity=qty,open_raw=o,close_raw=c,commission=commission,slippage_cost=abs(qty)*o*slip,cash=cash,shares=shares,equity=cash+shares*c))
        write_json(statefile,state)
    # Existing pending signal never overwritten; no backdated orders.
    if state['pending'] is None:
        # Shared calendar logic: never use an older close for a later session.
        from src.live_signal import forecast_status
        status=forecast_status(report,now,state)
        if not status['ready']:
            if state['journal']:
                pd.DataFrame(state['journal']).to_csv(directory/'journal.csv',index=False)
                return state
            raise RuntimeError(status['reason'])
        last=pd.Timestamp(status['required_date'])
        next_date=pd.Timestamp(status['execution_date'])
        opening=status['opening']
        if next_date<=pd.Timestamp(cfg['created_at_utc']): raise RuntimeError('Séance antérieure au gel')
        if state['last_settled']!=str(next_date.date()):
            mean,sigma,var,es=next_prediction(data)
            w,reason=target(mean,sigma,var,'Filtre risque',cfg)
            state['pending']=dict(mode='PROSPECTIF',version=cfg['version'],signal_date=str(last.date()),created_at_utc=now.isoformat(),
                execution_date=str(next_date.date()),market_open_utc=opening.isoformat(),snapshot_signal=report.name,
                signal_sha256=sha256(csv),mean_forecast=mean,volatility=sigma,VaR95=var,ES95=es,target_weight=w,reason=reason)
    write_json(statefile,state)
    if state['journal']: pd.DataFrame(state['journal']).to_csv(directory/'journal.csv',index=False)
    return state

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--report',type=Path);args=ap.parse_args()
    print(json.dumps(process(args.report),indent=2,ensure_ascii=False))
