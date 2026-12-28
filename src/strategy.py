"""Règles long/cash déterministes, données disponibles à la clôture du signal."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def config():
    return json.loads((ROOT/'configs/strategy.json').read_text())

def target(mean, sigma, var95, strategy, cfg, cost_multiplier=1):
    if strategy=='Cash': return 0.,'Liquidités'
    if strategy=='Buy & Hold': return 1.,'Exposition passive'
    threshold=max(cfg['round_trip_threshold'],2*(cfg['fee']+cfg['slippage'])*cost_multiplier)
    if not np.isfinite(mean) or mean<=threshold: return 0.,'Avantage prévu insuffisant après coûts'
    if strategy in ('Direction','Moyenne mobile'): return 1.,'Prévision supérieure au seuil' if strategy=='Direction' else 'Prix supérieur à la moyenne mobile'
    if strategy!='Filtre risque': raise ValueError(strategy)
    if not np.isfinite(sigma) or not np.isfinite(var95) or sigma<=0: return 0.,'Risque indisponible'
    w=min(1.,cfg['daily_vol_target']/sigma,cfg['max_var95']/max(var95,1e-12))
    return float(max(0.,w)), 'Exposition plafonnée par volatilité et VaR'
