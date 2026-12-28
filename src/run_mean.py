"""Rapports D03, même grille que le notebook, sans dépendance Jupyter."""
import json
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller
from statsmodels.stats.diagnostic import acorr_ljungbox
from src.market_context import context
from src.mean_models import tune_mean, fit_model, predict_one_step, metrics

def run():
    csv, root=context(tuning=True)
    out=root/'D03'; out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(csv,parse_dates=['Date']).set_index('Date').sort_index()
    df['SPY_lag1']=df.SPY_return.shift(1)
    data=df.dropna(subset=['TLT_return','SPY_lag1'])
    train=data.loc[:'2022']; val=data.loc['2023':'2024']; future=data.loc['2025':]
    selected,preds,fits,scores,grid=tune_mean(train,val)
    grid.to_csv(out/'hyperparametres.csv',index=False)
    if set(selected)!={'ARIMA','SARIMA','SARIMAX'}:
        raise RuntimeError('Au moins une famille D03 a échoué')
    (out/'configuration.json').write_text(json.dumps({'selected':selected,'champion_validation':scores.index[0],'selection_metric':'RMSE validation','train_end':'2022-12-30','validation_end':'2024-12-31','source':str(csv.relative_to(root.parents[1])) if root.parents[1] in csv.parents else csv.name},indent=2))
    tv=pd.concat([train,val]); future_preds={'Naif':np.zeros(len(future)), 'Moyenne historique':np.full(len(future),tv.TLT_return.mean())}
    diag=[]
    for name,spec in selected.items():
        fitted=fit_model(name,tv,spec)
        future_preds[name]=predict_one_step(name,fitted,future).to_numpy()
        for split,model in [('train',fits[name]),('train_validation',fitted)]:
            e=np.asarray(model.resid)
            diag.append(dict(model=name,fit=split,AIC=model.aic,BIC=model.bic,LB_p=acorr_ljungbox(e,lags=[10],return_df=True).lb_pvalue.iloc[0],ADF_train_p=adfuller(train.TLT_return)[1]))
    pd.DataFrame(diag).to_csv(out/'diagnostics.csv',index=False)
    pval=pd.DataFrame(preds,index=val.index)
    ptest=pd.DataFrame(future_preds,index=future.index)
    pval.to_csv(out/'previsions_validation_modeles.csv'); ptest.to_csv(out/'previsions_test_modeles.csv')
    scores.to_csv(out/'comparaison_validation.csv')
    pd.DataFrame({c:metrics(future.loc[:'2026-10-30'].TLT_return,ptest.loc[:'2026-10-30',c]) for c in ptest}).T.to_csv(out/'comparaison_test.csv')
    pd.DataFrame({'TLT_return_reel':future.TLT_return,'prediction':ptest.ARIMA}).to_csv(out/'previsions_test.csv')
    frames=[]
    for split,part in [('validation',pval),('test',ptest)]:
        dated=part.copy();dated['signal_date']=df.index.to_series().shift(1).reindex(dated.index)
        dated['actual']=df.TLT_return.reindex(dated.index);dated['split']=split
        dated.loc[(dated.index>'2026-10-30')&(dated.split=='test'),'split']='replay';frames.append(dated)
    pd.concat(frames).to_csv(out/'previsions_datees.csv')
    print(scores,flush=True)

if __name__=='__main__': run()
