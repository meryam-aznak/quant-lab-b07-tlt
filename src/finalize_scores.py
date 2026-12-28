"""Séparer strictement test académique et replay, sans réentraîner sur le test."""
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import binomtest
from src.mean_models import metrics
from src.volatility import qlike
ROOT=Path(__file__).resolve().parents[1]/'reports/final'
def run():
    d=ROOT/'D05'; p=pd.read_csv(d/'previsions.csv',parse_dates=['Date'])
    p.loc[(p.split=='test')&(p.Date>'2026-10-30'),'split']='replay'
    old=pd.read_csv(d/'comparaison.csv')
    scores=[]
    for (s,m),g in p.groupby(['split','model']):
        timing=old[(old.split==('test' if s=='replay' else s))&(old.model==m)].iloc[0]
        row=metrics(g.actual,g.prediction)
        scores.append(dict(split=s,model=m,**row,fit_seconds=timing.fit_seconds if m not in ['ARIMA','SARIMA','SARIMAX'] else np.nan,predict_seconds=timing.predict_seconds if m not in ['ARIMA','SARIMA','SARIMAX'] else np.nan))
    p.to_csv(d/'previsions.csv',index=False); pd.DataFrame(scores).to_csv(d/'comparaison_academique.csv',index=False)
    import json
    cfg=json.loads((d/'configuration.json').read_text()); cfg['counts']['test']=int(p[p.split=='test'].Date.nunique());cfg['counts']['replay']=int(p[p.split=='replay'].Date.nunique());(d/'configuration.json').write_text(json.dumps(cfg,indent=2))

    d=ROOT/'D04'
    for src,dest in [('previsions_risque.csv','verification_academique.csv'),('previsions_garch11.csv','verification_garch11_academique.csv')]:
        a=pd.read_csv(d/src,parse_dates=['Date'])
        a.loc[(a.split=='test')&(a.Date>'2026-10-30'),'split']='replay'
        rows=[]
        for s,g in a.groupby('split'):
            for lev,prob in [(95,.05),(99,.01)]:
                h=g[g[f'breach{lev}']==1]; n=len(g); k=len(h)
                rows.append(dict(split=s,level=lev,n=n,violations=k,expected=n*prob,rate=k/n,binomial_p=binomtest(k,n,prob).pvalue,
                mean_realized_tail_loss=(-h.return_actual).mean(),mean_ES_on_breaches=h[f'ES{lev}'].mean(),
                variance_MSE=((g.variance_forecast-g.variance_proxy)**2).mean(),constant_MSE=((g.constant_variance-g.variance_proxy)**2).mean()))
        pd.DataFrame(rows).to_csv(d/dest,index=False)
        a.to_csv(d/src,index=False)
if __name__=='__main__': run()
