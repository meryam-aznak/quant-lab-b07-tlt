"""Grilles finies, déclarées avant l'évaluation du test. Modifier ici si nécessaire."""
from itertools import product

# Rendements simples (d=0); saison de 5 séances comparée à des ordres non saisonniers via ARIMA.
ORDERS = [(0,0,1),(1,0,0),(1,0,1),(1,0,2),(2,0,1),(2,0,0),(0,0,2)]
MEAN_GRIDS = {
    'ARIMA': [{'order':o} for o in ORDERS],
    'SARIMA': [{'order':o,'seasonal_order':s} for o,s in product(
        [(1,0,0),(0,0,1),(1,0,1)],[(1,0,0,5),(0,0,1,5)])],
    'SARIMAX': [{'order':o,'seasonal_order':s} for o,s in product(
        [(0,0,1),(1,0,0),(1,0,1)],[(0,0,0,0),(1,0,0,5)])],
}
# Convention : p = nombre de retards de e² (ARCH), q = nombre de retards de h (GARCH).
RISK_GRIDS = [(1,0),(2,0),(1,1),(1,2),(2,1),(2,2)]
ML_GRIDS = {
    'Ridge':[{'alpha':a} for a in [.1,1,10,100,1000]],
    'RandomForest':[{'max_depth':d,'min_samples_leaf':l,'n_estimators':n}
                    for d,l,n in product([3,6],[10,30],[100,200])],
    'MLP':[{'hidden':h,'epochs':e,'learning_rate':lr,'weight_decay':wd}
           for h,e,lr,wd in product([8,16],[20,60],[.001,.003],[.001])],
}
