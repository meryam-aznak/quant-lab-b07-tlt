"""GARCH(p,q) avec paramètres positifs et stationnarité; prévisions causales."""
import numpy as np
from scipy.optimize import minimize


def next_variance(e,h,params,p,q,initial):
    w=params[0]; alpha=params[1:1+p]; beta=params[1+p:1+p+q]
    return float(w+sum(a*(e[-j]**2 if len(e)>=j else initial) for j,a in enumerate(alpha,1))
               +sum(b*(h[-j] if len(h)>=j else initial) for j,b in enumerate(beta,1)))


def variance_path(e,params,p,q,initial):
    h=np.empty(len(e))
    if len(h): h[0]=initial
    for i in range(1,len(e)):
        h[i]=next_variance(e[:i],h[:i],params,p,q,initial)
    return h


def fit_volatility(e,p,q):
    e=np.asarray(e,dtype=float); initial=max(float(np.var(e)),1e-8)
    def objective(params):
        h=variance_path(e,params,p,q,initial)
        if np.any(h<=0) or not np.isfinite(h).all(): return 1e30
        return float(.5*np.sum(np.log(h)+e**2/h))
    candidates=[]
    for a,b in ((.05,.85),(.15,.65),(.3,.4)):
        if not q: b=0
        start=[max(initial*(1-a-b),1e-8)]+[a/p]*p+([b/q]*q if q else [])
        fit=minimize(objective,start,method='SLSQP',
            bounds=[(1e-8,None)]+[(0,.999)]*(p+q),
            constraints=[{'type':'ineq','fun':lambda x:.999-np.sum(x[1:])}],
            options={'maxiter':400,'ftol':1e-8})
        if fit.success and np.isfinite(fit.fun) and np.sum(fit.x[1:])<=.99900001:
            candidates.append(fit)
    if not candidates: raise RuntimeError(f'ARCH/GARCH({p},{q}) non convergent')
    return min(candidates,key=lambda f:f.fun).x,initial


def forecast_variance(history_errors,future_errors,params,p,q,initial):
    errors=list(history_errors)
    h=list(variance_path(np.asarray(errors),params,p,q,initial))
    preds=[]
    for error in future_errors:
        ht=next_variance(errors,h,params,p,q,initial)
        if not np.isfinite(ht) or ht<=0: raise ValueError('Variance invalide')
        preds.append(ht); h.append(ht); errors.append(error)
    return np.asarray(preds)


def qlike(errors,variance):
    e=np.asarray(errors); h=np.asarray(variance)
    if e.shape!=h.shape or not len(e) or not np.isfinite(h).all() or np.any(h<=0):
        raise ValueError('Variance invalide')
    return float(np.mean(np.log(h)+e**2/h))
