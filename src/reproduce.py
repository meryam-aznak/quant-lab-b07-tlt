"""Reconstruction locale des livrables à partir du snapshot fourni (sans réseau)."""
import os
from src.data import ROOT,sha256
import json
def main():
    os.environ['QUANT_DATA_MODE']='final'
    snap=ROOT/'data/snapshots/20261226T200300Z-26b27ad1'
    metadata=json.loads((snap/'provenance.json').read_text())
    for f in metadata['files'].values():
        if sha256(snap/f['path'])!=f['sha256']: raise ValueError('Snapshot modifié')
    from src.run_mean import run as mean
    from src.risk import run as risk
    from src.ml_dl import run as ml
    from src.finalize_scores import run as scores
    from src.final_pipeline import run as backtest
    mean(); risk(); ml(); scores(); backtest()
if __name__=='__main__': main()
