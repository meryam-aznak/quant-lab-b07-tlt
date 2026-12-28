"""Vérification hors réseau des grilles, de la sélection et de la causalité."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import importlib.util
import numpy as np
import pandas as pd
from src.model_grids import MEAN_GRIDS, RISK_GRIDS, ML_GRIDS
from src.mean_models import metrics, tune_mean, predict_one_step
from src.volatility import variance_path, forecast_variance, fit_volatility, qlike


class TuningTests(unittest.TestCase):
    def test_grids(self):
        self.assertEqual({k:len(v) for k,v in MEAN_GRIDS.items()},
                         {'ARIMA':7,'SARIMA':6,'SARIMAX':6})
        self.assertEqual(len(RISK_GRIDS),6)
        self.assertIn((1,1),RISK_GRIDS)
        self.assertEqual({k:len(v) for k,v in ML_GRIDS.items()},
                         {'Ridge':5,'RandomForest':8,'MLP':8})
        self.assertIn({'order':(0,0,1)},MEAN_GRIDS['ARIMA'])

    def test_selection_and_failed_candidate(self):
        train=pd.DataFrame({'TLT_return':[.1,.2]})
        val=pd.DataFrame({'TLT_return':[.3,.4]})
        grid={'ARIMA':[{'order':(0,0,1)},{'order':(1,0,1)},{'order':(1,0,2)}]}
        def fit(name,history,spec):
            if spec['order']==(1,0,2): raise RuntimeError('non convergent')
            self.assertIs(history,train)
            return SimpleNamespace(aic=1,bic=2,spec=spec)
        def pred(name,future_fit,future):
            self.assertIs(future,val)
            return future.TLT_return if future_fit.spec['order']==(0,0,1) else pd.Series([0.,0.])
        with patch('src.mean_models.fit_model',side_effect=fit),patch('src.mean_models.predict_one_step',side_effect=pred):
            selected,preds,fits,scores,tuning=tune_mean(train,val,grid)
        self.assertEqual(selected['ARIMA']['order'],(0,0,1))
        self.assertEqual(scores.loc['ARIMA','RMSE'],0)
        self.assertEqual(tuning.status.tolist(),['ok','ok','failed'])
        self.assertEqual(tuning.selected.sum(),1)

    def test_mean_one_step_uses_observations_after_prediction(self):
        class State:
            def __init__(self,nobs,last): self.nobs=nobs;self.last=last
            def forecast(self,steps,**kwargs): return np.array([self.last])
            def extend(self,obs,**kwargs): return State(1,float(np.asarray(obs)[0]))
        f=pd.DataFrame({'TLT_return':[.02,.03,.04],'SPY_lag1':[0,0,0]})
        p=predict_one_step('ARIMA',State(10,1),f)
        np.testing.assert_allclose(p,[.01,.02,.03])
        f.loc[2,'TLT_return']=.99
        np.testing.assert_allclose(predict_one_step('ARIMA',State(10,1),f),p)

    def test_garch_11_compatibility(self):
        np.testing.assert_allclose(variance_path(np.array([1.,2.,3.]),[.1,.1,.8],1,1,1),[1.,1.,1.3])

    def test_variance_causal(self):
        hist=np.array([1.,2.,3.]); fut=np.array([4.,5.,6.])
        p=[.1,.1,.1,.6]
        x=forecast_variance(hist,fut,p,2,1,1.)
        fut[-1]=100.
        np.testing.assert_allclose(x,forecast_variance(hist,fut,p,2,1,1.))
        self.assertTrue(np.isfinite(qlike(fut,x)))

    def test_fit_garch_synthetic(self):
        e=np.random.default_rng(7).normal(size=120)
        for p,q in [(1,0),(1,1),(2,1)]:
            params,initial=fit_volatility(e,p,q)
            self.assertEqual(len(params),1+p+q)
            self.assertGreater(params[0],0)
            self.assertLessEqual(sum(params[1:]),.99900001)
            self.assertTrue(np.all(variance_path(e,params,p,q,initial)>0))

    def test_actual_ridge_and_random_forest_candidates(self):
        from src.ml_dl import make_model
        rng=np.random.default_rng(42)
        x=rng.normal(size=(80,4)); y=rng.normal(size=80)
        for name in ('Ridge','RandomForest'):
            for params in ML_GRIDS[name]:
                fitted=make_model(name,params).fit(x[:60],y[:60])
                pred=fitted.predict(x[60:])
                self.assertEqual(len(pred),20)
                self.assertTrue(np.isfinite(pred).all())
    
    @unittest.skipUnless(importlib.util.find_spec('statsmodels'),'statsmodels absent')
    def test_statsmodels_walk_forward(self):
        from src.mean_models import fit_model
        rng=np.random.default_rng(3)
        d=pd.DataFrame({'TLT_return':rng.normal(0,.01,100),'SPY_lag1':rng.normal(0,.01,100)})
        for name,spec in [('ARIMA',{'order':(0,0,1)}),
                          ('SARIMAX',{'order':(1,0,0),'seasonal_order':(0,0,0,0)})]:
            fit=fit_model(name,d.iloc[:90],spec)
            pred=predict_one_step(name,fit,d.iloc[90:])
            self.assertEqual(len(pred),10)
            self.assertTrue(np.isfinite(pred).all())

if __name__=='__main__': unittest.main()
