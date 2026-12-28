"""D03 : recherche chronologique et prévision à un pas, sans fuite."""
import json
from time import perf_counter
import warnings
import numpy as np
import pandas as pd
from src.model_grids import MEAN_GRIDS


def fit_model(name, history, spec):
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    y=100*history.TLT_return.to_numpy()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        if name=='ARIMA':
            fit=ARIMA(y,order=tuple(spec['order']),trend='c').fit()
        else:
            x=100*history[['SPY_lag1']].to_numpy() if name=='SARIMAX' else None
            fit=SARIMAX(y,exog=x,order=tuple(spec['order']),
                seasonal_order=tuple(spec['seasonal_order']),trend='c',
                enforce_stationarity=True,enforce_invertibility=True).fit(disp=False,maxiter=150)
    if not fit.mle_retvals.get('converged',True):
        raise RuntimeError('Optimisation non convergente')
    return fit


def predict_one_step(name, fitted, future):
    preds=[]; state=fitted; start=int(state.nobs)
    for i,(_,row) in enumerate(future.iterrows()):
        idx=start+i
        x=np.array([[100*row.SPY_lag1]]) if name=='SARIMAX' else None
        pred=state.forecast(steps=1,**({'exog':x} if x is not None else {}))
        preds.append(float(np.asarray(pred)[0])/100)
        obs=np.array([100*row.TLT_return])
        state=state.extend(obs,**({'exog':x} if x is not None else {}))
    pred=pd.Series(preds,index=future.index,name=name)
    if not np.isfinite(pred).all(): raise ValueError('Prévisions non finies')
    return pred


def metrics(actual,pred):
    y=np.asarray(actual); p=np.asarray(pred)
    if len(y)==0 or y.shape!=p.shape or not np.isfinite(p).all():
        raise ValueError('Prévisions invalides')
    return {'MAE':float(np.mean(abs(y-p))), 'RMSE':float(np.sqrt(np.mean((y-p)**2))),
            'Direction (%)':float(100*np.mean(np.sign(y)==np.sign(p)))}


def tune_mean(train,val,grids=None):
    """Le test n'est pas un argument : aucune sélection sur le test."""
    grids=MEAN_GRIDS if grids is None else grids
    preds={'Naif':pd.Series(0.,index=val.index),
           'Moyenne historique':pd.Series(train.TLT_return.mean(),index=val.index)}
    fits={}; selected={}; rows=[]
    for name,grid in grids.items():
        candidates=[]
        for spec in grid:
            start=perf_counter()
            row={'model':name,'params':json.dumps(spec),'status':'failed','RMSE':np.nan}
            try:
                fit=fit_model(name,train,spec)
                pred=predict_one_step(name,fit,val)
                row.update(metrics(val.TLT_return,pred),AIC=float(fit.aic),BIC=float(fit.bic),status='ok')
                candidates.append((row['RMSE'],spec,pred,fit))
            except Exception as exc:
                row['error']=f'{type(exc).__name__}: {exc}'
            row['seconds']=perf_counter()-start
            rows.append(row)
        if candidates:
            _,selected[name],preds[name],fits[name]=min(candidates,key=lambda t:t[0])
    tuning=pd.DataFrame(rows)
    tuning['selected']=tuning.apply(lambda r:r['status']=='ok' and r['params']==json.dumps(selected.get(r['model'])),axis=1)
    scores=pd.DataFrame({k:metrics(val.TLT_return,v) for k,v in preds.items()}).T.sort_values('RMSE')
    return selected,preds,fits,scores,tuning
