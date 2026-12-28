"""Moteur partagé de rééquilibrage long/cash. Aucun appel courtier."""
import math

def execute(cash,shares,price,weight,fee,slip):
    cash,shares,price,weight,fee,slip=map(float,(cash,shares,price,weight,fee,slip))
    if not all(map(math.isfinite,(cash,shares,price,weight,fee,slip))) or min(cash,shares,fee,slip)<0 or price<=0 or not 0<=weight<=1 or fee>=1 or slip>=1:
        raise ValueError('Paramètres d’exécution invalides')
    account=cash+shares*price
    if account<=0:raise ValueError('Capital nul')
    delta=weight*account-shares*price
    rate=(1+slip)*(1+fee)-1 if delta>=0 else 1-(1-slip)*(1-fee)
    qty=delta/(1+weight*rate if delta>=0 else 1-weight*rate)/price
    if abs(qty)<1e-9:qty=0.
    ex=price*(1+slip*(1 if qty>0 else -1 if qty<0 else 0))
    qty=max(-shares,min(qty,cash/(ex*(1+fee))))
    commission=abs(qty)*ex*fee
    return dict(cash=max(0.,cash-qty*ex-commission),shares=max(0.,shares+qty),quantity=qty,execution=ex,commission=commission,slippage_cost=abs(qty)*price*slip,turnover=abs(qty)*price/account)

def corporate_actions(cash,shares,dividend,split):
    """Pour un nouveau protocole raw uniquement. Dividend est USD par part détenue avant ex-date;
    split est le ratio (0 et 1 signifient aucun split). Pas d'imputation de données manquantes."""
    cash,shares,dividend,split=map(float,(cash,shares,dividend,split))
    if not all(map(math.isfinite,(cash,shares,dividend,split))) or min(cash,shares,dividend,split)<0:raise ValueError('Opération sur titre invalide')
    return cash+shares*dividend,shares*(split if split else 1.)
