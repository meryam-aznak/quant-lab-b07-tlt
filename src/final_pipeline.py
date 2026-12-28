"""Génération D06/D08 à partir de prévisions datées et d'un snapshot validé."""
from pathlib import Path
import os,json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.backtest import simulate,statistics,STRATEGIES
from src.strategy import config
ROOT=Path(__file__).resolve().parents[1]
SNAP='20261226T200300Z-26b27ad1'

def inputs(report=None,models=None):
    report=Path(report or ROOT/'reports'/'D02'/SNAP); models=Path(models or ROOT/'reports'/'final')
    prices=pd.read_csv(report/'tlt_clean.csv',parse_dates=['Date']).set_index('Date').sort_index()
    adj=prices['Adj Close']; factor=adj/prices.Close
    f=pd.DataFrame({'open_adj':prices.Open*factor,'close_adj':adj,'signal_date':prices.index.to_series().shift(1),
                   'ma_signal':(adj>adj.rolling(20).mean()).shift(1).fillna(False)},index=prices.index)
    risk=pd.read_csv(models/'D04/previsions_risque.csv',parse_dates=['Date','signal_date']).set_index('Date')
    risk=risk[risk.split.isin(['test','replay'])]
    merged=f.join(risk[['mean_forecast','volatility','VaR95','ES95']],how='inner')
    if not (merged.signal_date==risk.signal_date.reindex(merged.index)).all(): raise ValueError('Dates des signaux différentes')
    if not np.isfinite(merged[['mean_forecast','volatility','VaR95','ES95']]).all().all(): raise ValueError('Prévisions invalides')
    return merged

def run(report=None,models=None,out=None):
    cfg=config()
    out=Path(out or ROOT/'reports'); d6=out/'D06';d8=out/'D08'
    d6.mkdir(parents=True,exist_ok=True); d8.mkdir(parents=True,exist_ok=True)
    f=inputs(report,models); test=f.loc[cfg['test_start']:cfg['test_end']]
    rows=[]; journals=[]
    for m in [1,2]:
        for s in STRATEGIES:
            j=simulate(test,s,cfg,m); journals.append(j)
            rows.append(dict(strategy=s,cost_multiplier=m,**statistics(j,cfg)))
    j=pd.concat(journals); j.to_csv(d6/'journal.csv')
    j[j.order!='HOLD'].to_csv(d6/'trades.csv')
    pd.DataFrame(rows).to_csv(d6/'comparaison.csv',index=False)
    stability=[]
    for s in STRATEGIES:
        part=j[(j.strategy==s)&(j.cost_multiplier==1)]
        for year,g in part.groupby(part.index.year):
            stability.append(dict(strategy=s,year=year,net_return=(1+g.portfolio_return).prod()-1,annual_vol=g.portfolio_return.std()*np.sqrt(252),trades=(g.order!='HOLD').sum()))
    pd.DataFrame(stability).to_csv(d6/'stabilite.csv',index=False)
    fig,ax=plt.subplots(2,1,figsize=(11,7),sharex=True)
    for s in STRATEGIES:
        g=j[(j.strategy==s)&(j.cost_multiplier==1)];ax[0].plot(g.index,g.equity,label=s);ax[1].plot(g.index,g.drawdown*100,label=s)
    ax[0].set_ylabel('Capital (USD)');ax[0].legend(ncol=3);ax[1].set_ylabel('Drawdown (%)');ax[1].set_xlabel('Séance')
    fig.suptitle('B07 TLT : backtest académique, coûts par côté 0,10 %');fig.tight_layout();fig.savefig(d6/'capital_drawdown.png',dpi=150);plt.close(fig)
    # Replay distinct et explicitement rétrospectif, avec compte indépendant.
    post=f.loc[cfg['replay_start']:cfg['replay_end']]
    if len(post):
        p=simulate(post,'Filtre risque',cfg);p.insert(0,'mode','REPLAY_RETROSPECTIF');p.insert(1,'strategy_version',cfg['version']);p.to_csv(d8/'journal_replay.csv')
    if (Path(models or ROOT/'reports'/'final')/'D05/previsions.csv').exists():
        predictions=pd.read_csv(Path(models or ROOT/'reports'/'final')/'D05/previsions.csv',parse_dates=['Date']).set_index('Date')
        econ=[]
        for name,g in predictions[predictions.split=='test'].groupby('model'):
            part=test.join(g[['prediction','actual']],how='inner')
            if len(part)!=len(test): continue
            part=part.assign(mean_forecast=part.prediction)
            for strat in ['Direction','Filtre risque']:
                econ.append(dict(model=name,strategy=strat,RMSE=float(np.sqrt(((part.actual-part.prediction)**2).mean())),**statistics(simulate(part,strat,cfg),cfg)))
        pd.DataFrame(econ).to_csv(d6/'comparaison_modeles_trading.csv',index=False)
    spy=pd.read_csv(Path(report or ROOT/'reports'/'D02'/SNAP)/'spy_clean.csv',parse_dates=['Date']).set_index('Date')
    ref=test.copy();ref['open_adj']=spy.Open*spy['Adj Close']/spy.Close;ref['close_adj']=spy['Adj Close']
    benchmark=simulate(ref,'Buy & Hold',cfg);benchmark.to_csv(d6/'benchmark_spy.csv')
    pd.DataFrame([dict(asset='SPY',**statistics(benchmark,cfg))]).to_csv(d6/'benchmark_spy_stats.csv',index=False)
    f.to_csv(d6/'inputs_dated.csv')
    print(pd.DataFrame(rows).to_string(index=False))

if __name__=='__main__': run()
