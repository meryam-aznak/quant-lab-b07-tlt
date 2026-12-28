"""Expérience complémentaire indépendante de B07-v1. Ne modifie aucun fichier gelé."""
from pathlib import Path
import json
from time import perf_counter
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from src.ml_dl import features, metrics, make_model
from src.mean_models import fit_model
from src.volatility import qlike
from src.risk import risk_limits
from src.paper import next_prediction
from src.strategy import target, config
from src.data import ROOT, sha256
from src.live_signal import forecast_status, validated_snapshot, position_action

FROZEN=ROOT/'reports/final'
HISTORY=ROOT/'reports/D02/20261226T200300Z-26b27ad1'
OUT=ROOT/'reports/extensions_v2'
GRIDS=[dict(max_iter=80,max_leaf_nodes=7,l2_regularization=1.),dict(max_iter=120,max_leaf_nodes=15,l2_regularization=1.)]

def load_history():
    return pd.read_csv(HISTORY/'series_synchronisees.csv',parse_dates=['Date']).set_index('Date')

def gb(spec):
    return HistGradientBoostingRegressor(**spec,random_state=42)

def gradient_experiment(df):
    x=features(df)
    train=x.loc[:'2022']; val=x.loc['2023':'2024']; test=x.loc['2025':'2026-10-30']
    cols=list(x.drop(columns=['signal_date','target']))
    trials=[]; predictions=[]
    def run(spec,hist,part):
        model=gb(spec); t=perf_counter(); model.fit(hist[cols],hist.target); a=perf_counter()-t
        t=perf_counter(); p=model.predict(part[cols]); b=perf_counter()-t
        return p,a,b
    def record(split,part,p):
        predictions.append(pd.DataFrame(dict(Date=part.index,signal_date=part.signal_date.values,split=split,model='Gradient Boosting',actual=part.target.values,prediction=p)))
    for spec in GRIDS:
        p,ft,pt=run(spec,train,val)
        trials.append(dict(params=spec,**metrics(val.target,p),fit_seconds=ft,predict_seconds=pt))
    best=min(trials,key=lambda row:row['RMSE'])['params']
    p,ft,pt=run(best,train,val); record('validation',val,p)
    p,ft,pt=run(best,pd.concat([train,val]),test);record('test',test,p)
    f=pd.concat(predictions,ignore_index=True)
    rows=[]
    for split,g in f.groupby('split'):
        rows.append(dict(split=split,model='Gradient Boosting',**metrics(g.actual,g.prediction)))
    for trial in trials: trial['selected']=trial['params']==best
    return pd.DataFrame(trials),f,pd.DataFrame(rows),best

def ewma_variances(history, future, lam=.94):
    """Résidus en %, variance prévue avant observation de chaque résidu futur."""
    v=max(float(np.var(history)),1e-12)
    for e in history: v=lam*v+(1-lam)*e*e
    out=[]
    for e in future:
        out.append(v); v=lam*v+(1-lam)*e*e
    return np.asarray(out)

def risk_experiment(df):
    risk=pd.read_csv(FROZEN/'D04/previsions_risque.csv',parse_dates=['Date','signal_date'])
    data=df.assign(SPY_lag1=df.SPY_return.shift(1)).dropna()
    spec=json.loads((FROZEN/'D03/configuration.json').read_text())['selected']['ARIMA']
    rows=[]; paths=[]
    for phase,cutoff in [('validation','2022'),('test','2024')]:
        hist=data.loc[:cutoff]
        err_hist=np.asarray(fit_model('ARIMA',hist,spec).resid)
        r=risk[risk.split==phase].copy()
        if phase=='test':r=r[r.Date<='2026-10-30']
        err=100*(r.return_actual-r.mean_forecast).to_numpy()
        for name,h in [('Variance constante',np.full(len(r),max(float(np.var(err_hist)),1e-12))),('EWMA(0,94)',ewma_variances(err_hist,err)),('GARCH(1,1)',r.variance_forecast.to_numpy()*10000)]:
            v95,e95=risk_limits(r.mean_forecast.to_numpy(),np.sqrt(h)/100,.05)
            v99,e99=risk_limits(r.mean_forecast.to_numpy(),np.sqrt(h)/100,.01)
            rows.append({'split':phase,'model':name,'QLIKE':qlike(err,h),'variance_MSE':float(np.mean((h-err**2)**2))/1e8,'exceptions95':int((-r.return_actual.to_numpy()>v95).sum()),'exceptions99':int((-r.return_actual.to_numpy()>v99).sum()),'n':len(r)})
            paths.append(pd.DataFrame({'Date':r.Date,'signal_date':r.signal_date,'split':phase,'model':name,'sigma':np.sqrt(h)/100,'VaR95':v95,'ES95':e95,'VaR99':v99,'ES99':e99,'actual':r.return_actual}))
    return pd.DataFrame(rows),pd.concat(paths,ignore_index=True)

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    df=load_history()
    trials,forecasts,stats,best=gradient_experiment(df)
    old=pd.read_csv(FROZEN/'D05/previsions.csv')
    old=old[old.split.isin(['validation','test'])].copy()
    old=old[(old.split!='test')|(old.Date<='2026-10-30')]
    pooled=pd.concat([old,forecasts],ignore_index=True)
    # common dates and actuals checked explicitly
    for split,g in pooled.groupby('split'):
        ref=g[g.model=='ARIMA'].sort_values('Date')
        for name,t in g.groupby('model'):
            t=t.sort_values('Date')
            assert np.array_equal(pd.to_datetime(t.Date).to_numpy(),pd.to_datetime(ref.Date).to_numpy()),name
            assert np.allclose(t.actual,ref.actual),name
    table=[]
    for (split,name),g in pooled.groupby(['split','model']):table.append(dict(split=split,model=name,**metrics(g.actual,g.prediction)))
    comp=pd.DataFrame(table)
    winner=comp[comp.split=='validation'].sort_values('RMSE').iloc[0].model
    r,paths=risk_experiment(df)
    rwin=r[r.split=='validation'].sort_values('QLIKE').iloc[0].model
    for name,f in [('gradient_hyperparametres',trials),('gradient_previsions',forecasts),('benchmark_rendement',comp),('benchmark_risque',r),('previsions_risque',paths)]:
        f.to_csv(OUT/f'{name}.csv',index=False)
    (OUT/'configuration.json').write_text(json.dumps(dict(version='B07-extension-v2',champion_validation=winner,risk_champion_validation=rwin,gradient_params=best,source=HISTORY.name,source_sha256=sha256(HISTORY/'series_synchronisees.csv'),note='Exploration distincte, aucune modification du journal B07-v1; sélection RMSE/QLIKE validation sur période historique déjà connue.'),indent=2),encoding='utf-8')
    print(comp.to_string(index=False));print(r.to_string(index=False));print(winner,rwin)

def forecast_champion(data):
    """Prévision informative sur modèle validé; entraînement à fin 2024, sans écriture D08."""
    spec=json.loads((OUT/'configuration.json').read_text())
    name=spec['champion_validation']
    frozen=load_history()
    # Refuse data older than frozen history; retain known frozen data and append new.
    if data.index.max()<frozen.index.max():raise ValueError('Historique trop ancien')
    d=pd.concat([frozen,data.loc[data.index>frozen.index.max()]])
    if name in ('ARIMA','SARIMA','SARIMAX'):
        order=json.loads((FROZEN/'D03/configuration.json').read_text())['selected'][name]
        frame=d.assign(SPY_lag1=d.SPY_return.shift(1)).dropna()
        state=fit_model(name,frame.loc[:'2024'],order)
        for _,row in frame.loc['2025':].iterrows():
            x=np.array([[100*row.SPY_lag1]]) if name=='SARIMAX' else None
            state=state.extend(np.array([100*row.TLT_return]),**({'exog':x} if x is not None else {}))
        kwargs={'exog':np.array([[100*d.SPY_return.iloc[-1]]])} if name=='SARIMAX' else {}
        mu=float(np.asarray(state.forecast(1,**kwargs))[0])/100
    elif name=='Naif':mu=0.
    elif name=='Moyenne historique':mu=float(d.loc[:'2024','TLT_return'].mean())
    else:
        # Only placeholder target required to retain next-session feature row; its value is never trained upon.
        dummy=d.iloc[[-1]].copy();dummy.index=[d.index[-1]+pd.Timedelta(days=1)];dummy['TLT_return']=0.
        feat=features(pd.concat([d,dummy])); hist=feat.loc[:'2024']; nextrow=feat.iloc[[-1]]
        cols=list(hist.drop(columns=['signal_date','target']))
        model=gb(spec['gradient_params']) if name=='Gradient Boosting' else make_model(name,json.loads((FROZEN/'D05/configuration.json').read_text())['selected'][name])
        model.fit(hist[cols],hist.target);mu=float(model.predict(nextrow[cols])[0])
    # Same ARIMA/GARCH risk as reference experiment, deliberately not a model-specific volatility.
    _,sigma,_,_=next_prediction(data);v,e=risk_limits(mu,sigma,.05)
    return dict(model=name,mean_forecast=mu,volatility=sigma,VaR95=float(v),ES95=float(e))

def automatic_preview(report,state,now=None):
    status=forecast_status(report,now,{})
    if not status['ready']:return status
    data=validated_snapshot(report)
    result=forecast_champion(data)
    w,why=target(result['mean_forecast'],result['volatility'],result['VaR95'],'Filtre risque',config())
    raw=pd.read_csv(Path(report)/'tlt_clean.csv')
    action,current=position_action(state['cash'],state['shares'],float(raw.Close.iloc[-1]),w)
    return dict(status,**result,target_weight=w,reason=why,order=action,current_weight=current)

if __name__=='__main__':run()
