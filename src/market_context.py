"""Une seule source de données pour D03–D05, en mode LIVE ou DEMO."""
import json
import os
from pathlib import Path
from src.data import ROOT, latest_live_report, sha256

def context(*, tuning=False):
    mode = os.environ.get('QUANT_DATA_MODE','live').lower()
    if mode == 'final':
        explicit = os.environ.get('QUANT_FROZEN_REPORT', '20261226T200300Z-26b27ad1')
        csv = ROOT/'reports'/'D02'/explicit/'series_synchronisees.csv'
        return csv, ROOT/'reports'/'final'
    if mode == 'demo':
        output=ROOT/'reports'/'demo'
        return ROOT/'reports/20261119T182124Z/series_synchronisees.csv', output/'tuning' if tuning else output
    if mode != 'live':
        raise ValueError('QUANT_DATA_MODE doit être live ou demo')
    explicit = os.environ.get('QUANT_LIVE_REPORT')
    latest = latest_live_report()
    if latest is None:
        raise RuntimeError('Pas de données LIVE validées jusqu’à la dernière clôture disponible. Exécuter python -m src.data --mode update.')
    report = Path(explicit).resolve() if explicit else latest
    q = json.loads((report/'qualite.json').read_text(encoding='utf-8'))
    ref = json.loads((latest/'qualite.json').read_text(encoding='utf-8'))
    csv = report/'series_synchronisees.csv'
    if (q['status'] != 'validated' or q['source']['mode'] != 'update'
            or q['source']['expected_sessions'] != ref['source']['expected_sessions']
            or sha256(csv) != q['outputs']['series_synchronisees.csv']):
        raise RuntimeError('Rapport LIVE non valide ou périmé')
    output=ROOT/'reports'/'live'/report.name
    return csv, output/'tuning' if tuning else output

