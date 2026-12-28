"""Actualisation contrôlée de toute la chaîne D02–D05, sans modifier les rapports gelés."""
import argparse
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
from src.data import ROOT, run, latest_live_report


def evaluate_report(report: Path | None = None, *, demo: bool = False):
    env = os.environ.copy()
    env['QUANT_DATA_MODE'] = 'demo' if demo else 'live'
    if demo:
        env.pop('QUANT_LIVE_REPORT',None)
        target = ROOT/'reports'/'demo'/'tuning'
    else:
        report = report or latest_live_report()
        if report is None:
            raise RuntimeError('Actualiser et valider les données avant de recalculer les modèles.')
        env['QUANT_LIVE_REPORT'] = str(report.resolve())
        target = ROOT/'reports'/'live'/report.name/'tuning'
    (target/'D03').mkdir(parents=True,exist_ok=True)
    (target/'execution.json').unlink(missing_ok=True)
    for module in ('src.run_mean','src.risk','src.ml_dl'):
        subprocess.run([sys.executable,'-m',module],cwd=ROOT,env=env,check=True)
    (target/'execution.json').write_text(json.dumps({'status':'completed','mode':env['QUANT_DATA_MODE'],
            'report':report.name if report and not demo else '20261119T182124Z'},indent=2),encoding='utf-8')
    return target


def main():
    parser = argparse.ArgumentParser(description='Actualiser les données et recalculer D03–D05')
    parser.add_argument('--demo',action='store_true',help='Reproduire hors réseau le snapshot gelé')
    parser.add_argument('--data-only',action='store_true',help='Actualiser D02 sans recalcul des modèles')
    args = parser.parse_args()
    if args.demo:
        if not args.data_only:
            evaluate_report(demo=True)
        return
    report = run(argparse.Namespace(mode='update'))
    q = json.loads((report/'qualite.json').read_text(encoding='utf-8'))
    if q['status'] != 'validated':
        raise SystemExit('Actualisation non validée : aucun modèle recalculé.')
    if not args.data_only:
        evaluate_report(report)


if __name__ == '__main__':
    main()
