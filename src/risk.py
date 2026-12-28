"""D04 : comparer ARCH/GARCH sur validation, puis tester les configurations gelées."""
from pathlib import Path
import json
from time import perf_counter
import numpy as np
import pandas as pd
from scipy.stats import norm, binomtest
from src.volatility import variance_path, fit_volatility, forecast_variance, qlike
from src.model_grids import RISK_GRIDS
from src.mean_models import fit_model, predict_one_step
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def variance(e, p, initial):
    """Compatibilité : GARCH(1,1)."""
    return variance_path(np.asarray(e),p,1,1,initial)


def fit_garch(e):
    return fit_volatility(e,1,1)


def risk_limits(mu,sigma,alpha):
    z=norm.ppf(alpha)
    return -mu-sigma*z, -mu+sigma*norm.pdf(z)/alpha


def run():
    from src.market_context import context
    from statsmodels.stats.diagnostic import het_arch, acorr_ljungbox
    CSV, report_root = context(tuning=True)
    OUT=report_root/'D04'; OUT.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(CSV,parse_dates=['Date']).set_index('Date').sort_index()
    df['SPY_lag1']=df.SPY_return.shift(1)
    df=df.dropna(subset=['TLT_return','SPY_lag1'])
    train=df.loc[:'2022']; val=df.loc['2023':'2024']; test=df.loc['2025':]
    spec=json.loads((report_root/'D03/configuration.json').read_text(encoding='utf-8'))['selected']['ARIMA']
    # Même prévision de moyenne ARIMA retenue en D03 pour chaque candidat de risque.
    mean_fit=fit_model('ARIMA',train,spec)
    e=np.asarray(mean_fit.resid) # pourcentage, cf. D03
    mu=predict_one_step('ARIMA',mean_fit,val)
    actual_err=100*(val.TLT_return.to_numpy()-mu.to_numpy())
    tuning=[]; fits={}
    for p,q in RISK_GRIDS:
        label=f'ARCH({p})' if q==0 else f'GARCH({p},{q})'
        row=dict(model=label,p=p,q=q,status='failed',QLIKE=np.nan)
        t=perf_counter()
        try:
            params,initial=fit_volatility(e,p,q)
            h=forecast_variance(e,actual_err,params,p,q,initial)
            row.update(status='ok',QLIKE=qlike(actual_err,h),
                       variance_MSE=float(np.mean((h-actual_err**2)**2))/1e8,
                       persistence=float(np.sum(params[1:])))
            fits[(p,q)]=(row['QLIKE'],params,initial)
        except Exception as exc:
            row['error']=f'{type(exc).__name__}: {exc}'
        row['seconds']=perf_counter()-t; tuning.append(row)
    tab=pd.DataFrame(tuning)
    if not fits or (1,1) not in fits:
        tab.to_csv(OUT/'hyperparametres.csv',index=False)
        raise RuntimeError('GARCH(1,1) ou tous les candidats ont échoué : consulter hyperparametres.csv')
    selected=min(fits,key=lambda k:fits[k][0])
    tab['selected']=(tab.p==selected[0])&(tab.q==selected[1])
    tab.to_csv(OUT/'hyperparametres.csv',index=False)
    (OUT/'configuration.json').write_text(json.dumps({'selected':{'p':selected[0],'q':selected[1]},
        'mean_order':spec,'selection_metric':'QLIKE validation'},indent=2),encoding='utf-8')
    scores=[]; diagnostics=[]; param_rows=[]; outputs=[]; comparison=[]; baseline_outputs=[]; baseline_scores=[]
    for split,hist,future in [('validation',train,val),('test',pd.concat([train,val]),test)]:
        fitted=mean_fit if split=='validation' else fit_model('ARIMA',hist,spec)
        e=np.asarray(fitted.resid)
        pred=mu if split=='validation' else predict_one_step('ARIMA',fitted,future)
        errs=100*(future.TLT_return.to_numpy()-pred.to_numpy())
        for p,q in dict.fromkeys([selected,(1,1)]):
            params,initial=(fits[(p,q)][1:] if split=='validation' else fit_volatility(e,p,q))
            h=forecast_variance(e,errs,params,p,q,initial)
            comparison.append(dict(split=split,model=f'ARCH({p})' if q==0 else f'GARCH({p},{q})',
                selected=(p,q)==selected,QLIKE=qlike(errs,h),variance_MSE=float(np.mean((h-errs**2)**2))/1e8))
            is_selected=(p,q)==selected
            label_order=f'ARCH({p})' if q==0 else f'GARCH({p},{q})'
            z=e/np.sqrt(variance_path(e,params,p,q,initial))
            for label,series in [('ARIMA',e),('ARCH_GARCH_standardises',z)]:
                lm,pv,_,_=het_arch(series,nlags=10,ddof=sum(spec['order'][::2]) if label=='ARIMA' else 0)
                diagnostics.append(dict(split=split,model=label_order,selected=is_selected,residus=label,ARCH_LM=lm,ARCH_p=pv,
                    LB_p=acorr_ljungbox(series,lags=[10],return_df=True).lb_pvalue.iloc[0],
                    LB_carres_p=acorr_ljungbox(series**2,lags=[10],return_df=True).lb_pvalue.iloc[0]))
            param_rows.append(dict(split=split,model=label_order,selected=is_selected,p=p,q=q,omega_pct2=params[0],
                alpha=json.dumps(params[1:1+p].tolist()),beta=json.dumps(params[1+p:].tolist()),persistance=sum(params[1:])))
            sigma=np.sqrt(h)/100; v95,es95=risk_limits(pred.to_numpy(),sigma,.05); v99,es99=risk_limits(pred.to_numpy(),sigma,.01)
            f=pd.DataFrame(dict(Date=future.index,split=split,signal_date=df.index.to_series().shift(1).loc[future.index].values,
                return_actual=future.TLT_return.values,mean_forecast=pred.values,volatility=sigma,
                variance_forecast=h/10000,variance_proxy=(errs/100)**2,constant_variance=initial/10000,
                VaR95=v95,ES95=es95,VaR99=v99,ES99=es99,
                breach95=(-future.TLT_return.values>v95).astype(int),breach99=(-future.TLT_return.values>v99).astype(int)))
            if is_selected: outputs.append(f)
            if (p,q)==(1,1): baseline_outputs.append(f)
            for level,prob in [(95,.05),(99,.01)]:
                hit=f[f[f'breach{level}']==1]; n=len(f); k=len(hit)
                score=dict(split=split,level=level,n=n,violations=k,expected=n*prob,rate=k/n,
                    binomial_p=binomtest(k,n,prob).pvalue,mean_realized_tail_loss=(-hit.return_actual).mean(),
                    mean_ES_on_breaches=hit[f'ES{level}'].mean(),variance_MSE=((f.variance_forecast-f.variance_proxy)**2).mean(),
                    constant_MSE=((f.constant_variance-f.variance_proxy)**2).mean())
                if is_selected: scores.append(score)
                if (p,q)==(1,1): baseline_scores.append(score)
    allf=pd.concat(outputs,ignore_index=True)
    for name,frame in [('previsions_risque',allf),('diagnostics',pd.DataFrame(diagnostics)),
                       ('parametres',pd.DataFrame(param_rows)),('verification',pd.DataFrame(scores)),
                       ('comparaison_variance',pd.DataFrame(comparison)),
                       ('previsions_garch11',pd.concat(baseline_outputs,ignore_index=True)),
                       ('verification_garch11',pd.DataFrame(baseline_scores))]:
        frame.to_csv(OUT/f'{name}.csv',index=False)
    f=allf[allf.split=='test']; fig,ax=plt.subplots(2,1,figsize=(12,7),sharex=True)
    ax[0].plot(f.Date,np.sqrt(f.variance_proxy)*100,alpha=.35,label='Erreur absolue')
    ax[0].plot(f.Date,f.volatility*100,label='Volatilité prévue');ax[0].set_ylabel('% par séance');ax[0].legend()
    ax[1].plot(f.Date,-f.return_actual*100,alpha=.5,label='Perte réalisée')
    ax[1].plot(f.Date,f.VaR95*100,label='VaR 95%');ax[1].plot(f.Date,f.ES95*100,label='ES 95%')
    ax[1].set_ylabel('% du capital exposé');ax[1].legend()
    fig.suptitle(f'TLT — risque hors échantillon, ordre retenu {selected}')
    fig.tight_layout();fig.savefig(OUT/'risque_test.png',dpi=150);plt.close(fig)
    print(tab.to_string(index=False));print(pd.DataFrame(scores).to_string(index=False))

if __name__=='__main__': run()
