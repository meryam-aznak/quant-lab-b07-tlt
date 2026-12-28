"""D02 B07: collecter, conserver, contrôler et visualiser les séries TLT/SPY."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timezone, date, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import shutil
from uuid import uuid4
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']


def normalize(raw: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Uniformise un CSV Yahoo/yfinance ou un DataFrame yfinance."""
    df = raw.copy()
    if isinstance(df.columns, pd.MultiIndex):
        if ticker in df.columns.get_level_values(-1):
            df = df.xs(ticker, axis=1, level=-1)
        else:
            df.columns = df.columns.get_level_values(0)
    if 'Date' not in df.columns:
        df = df.reset_index()
    if 'Datetime' in df.columns and 'Date' not in df.columns:
        df = df.rename(columns={'Datetime':'Date'})
    if 'Date' not in df.columns:
        raise ValueError('Colonne Date introuvable')
    if 'Adj Close' not in df.columns:
        raise ValueError('Adj Close absent : conserver des prix ajustés est nécessaire pour le protocole choisi')
    missing = [x for x in FIELDS if x not in df.columns]
    if missing:
        raise ValueError(f'Colonnes manquantes pour {ticker}: {missing}')
    if 'Ticker' in df.columns and not df['Ticker'].astype(str).str.upper().eq(ticker).all():
        raise ValueError(f'Ticker inattendu dans le fichier {ticker}')
    df = df[['Date'] + FIELDS].copy()
    def session_date(value):
        # Conserver la date locale de séance même si les offsets changent (DST).
        if pd.isna(value) or isinstance(value, (int, float, np.integer, np.floating)):
            return pd.NaT
        try:
            return pd.Timestamp(value).tz_localize(None).normalize()
        except (ValueError, TypeError, OverflowError):
            return pd.NaT
    df['Date'] = pd.to_datetime(df['Date'].map(session_date), errors='coerce')
    for col in FIELDS:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df['Ticker'] = ticker
    return df[['Date','Ticker'] + FIELDS]


def download(ticker: str, start: str, end_exclusive: str, *, raw_output: bool = False) -> pd.DataFrame:
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError('Installez les dépendances: pip install -r requirements.txt') from exc
    raw = yf.Ticker(ticker).history(start=start, end=end_exclusive, auto_adjust=False, actions=False, timeout=30)
    if raw.empty:
        raise RuntimeError(f'Aucune donnée reçue pour {ticker}')
    return raw if raw_output else normalize(raw, ticker)


def audit(df: pd.DataFrame, ticker: str) -> tuple[dict, pd.DataFrame]:
    d = df.copy()
    d['Date'] = pd.to_datetime(d['Date'], errors='coerce')
    invalid_date = d['Date'].isna()
    duplicates = d.duplicated('Date', keep=False) & ~invalid_date
    numeric = FIELDS
    missing_numeric = d[numeric].isna().any(axis=1)
    nonfinite = pd.DataFrame(np.isinf(d[numeric]), index=d.index).any(axis=1)
    weekend = d['Date'].dt.day_of_week >= 5
    bad_prices = (d[['Open','High','Low','Close','Adj Close']] <= 0).any(axis=1)
    bad_volume = d['Volume'] < 0
    high_low = (d['High'] < d['Low']) | (d['High'] < d[['Open','Close']].max(axis=1)) | (d['Low'] > d[['Open','Close']].min(axis=1))
    ordered = d.sort_values('Date').copy()
    ordered['adjusted_return'] = ordered['Adj Close'].pct_change(fill_method=None)
    extreme = ordered['adjusted_return'].abs() > 0.20  # alerte de revue, pas suppression automatique
    flagged = pd.DataFrame({'Date':d['Date'], 'Ticker':ticker,
        'invalid_date':invalid_date, 'duplicate_date':duplicates,
        'missing_numeric':missing_numeric, 'nonfinite_numeric':nonfinite, 'weekend_date':weekend, 'nonpositive_price':bad_prices,
        'negative_volume':bad_volume, 'ohlc_inconsistent':high_low})
    extreme_dates = set(ordered.loc[extreme, 'Date'].dropna())
    flagged['extreme_adjusted_return_over_20pct'] = flagged['Date'].isin(extreme_dates)
    issue_cols = [c for c in flagged.columns if c not in ('Date','Ticker')]
    flagged = flagged.loc[flagged[issue_cols].any(axis=1)].copy()
    stats = {'ticker':ticker, 'rows':int(len(d)), 'first_date':str(d['Date'].min().date()) if d['Date'].notna().any() else None,
        'last_date':str(d['Date'].max().date()) if d['Date'].notna().any() else None,
        'missing_by_column':{c:int(d[c].isna().sum()) for c in numeric},
        'issue_counts':{c:int(flagged[c].sum()) for c in issue_cols},
        'flagged_rows':int(len(flagged)),
        'chronological':bool(d['Date'].dropna().is_monotonic_increasing),
        'weekend_rows':int((d['Date'].dt.day_of_week >= 5).sum())}
    return stats, flagged


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plot_series(dfs: dict[str,pd.DataFrame], dest: Path) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
    for ticker, df in dfs.items():
        ordered = df.dropna(subset=['Date','Adj Close']).sort_values('Date').drop_duplicates('Date')
        if ordered.empty: continue
        base = ordered['Adj Close'].iloc[0]
        axes[0].plot(ordered['Date'], 100 * ordered['Adj Close'] / base, label=ticker)
        ret = ordered['Adj Close'].pct_change(fill_method=None)
        axes[1].plot(ordered['Date'], ret * 100, label=ticker, linewidth=.65, alpha=.8)
    axes[0].set_title('TLT et SPY — indices de prix ajustés (base 100)')
    axes[0].set_ylabel('Indice (base 100)')
    axes[1].set_title('Rendements journaliers calculés sur prix ajustés')
    axes[1].set_ylabel('Rendement (%)')
    axes[1].set_xlabel('Date')
    for ax in axes:
        ax.grid(alpha=.2); ax.legend()
    fig.tight_layout(); fig.savefig(dest, dpi=160); plt.close(fig)


# D02 : seules les corrections déterministes sont automatiques.
TICKERS = ('TLT', 'SPY')
CRITICAL = ('invalid_date', 'duplicate_date', 'missing_numeric', 'nonfinite_numeric',
            'nonpositive_price', 'negative_volume', 'ohlc_inconsistent', 'weekend_date')


def clean_frame(raw: pd.DataFrame, ticker: str):
    """Normaliser, auditer, dédupliquer à l'identique et trier sans imputer."""
    df = normalize(raw, ticker).reset_index(drop=True)
    before, issues_before = audit(df, ticker)
    duplicate = df.duplicated(keep='first')
    removed = df.loc[duplicate].copy()
    removed.insert(0, 'normalized_row_number', removed.index + 1)
    cleaned = df.loc[~duplicate].sort_values('Date', kind='stable').reset_index(drop=True)
    after, issues_after = audit(cleaned, ticker)
    actions = {'identical_duplicates_removed': int(duplicate.sum()),
               'chronological_sort_needed': not before['chronological'],
               'rows_before': len(df), 'rows_after': len(cleaned)}
    blockers = [key for key in CRITICAL if after['issue_counts'][key]]
    if cleaned.empty:
        blockers.append('empty_dataset')
    return cleaned, {
        'before': before, 'after': after, 'actions': actions, 'blockers': blockers,
    }, issues_before, issues_after, removed


def synchronize(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Séries communes, rendements causaux, sans interpolation ni normalisation ML."""
    merged = frames['TLT'][['Date','Adj Close']].rename(columns={'Adj Close':'TLT_Adj_Close'}).merge(
        frames['SPY'][['Date','Adj Close']].rename(columns={'Adj Close':'SPY_Adj_Close'}),
        on='Date', how='inner', validate='one_to_one').sort_values('Date').reset_index(drop=True)
    for ticker in TICKERS:
        merged[ticker+'_return'] = merged[ticker+'_Adj_Close'].pct_change(fill_method=None)
    return merged


def process_frames(raw_frames: dict[str, pd.DataFrame], reports: Path, *, source: dict | None = None) -> dict:
    """D02 réutilisable : rapport avant/après; export uniquement si données admissibles."""
    reports.mkdir(parents=True, exist_ok=False)
    frames, stats, before, after, removed = {}, {}, [], [], []
    blockers, warnings = [], []
    for ticker in TICKERS:
        try:
            frames[ticker], stats[ticker], a, b, c = clean_frame(raw_frames[ticker], ticker)
        except (ValueError, TypeError, AttributeError, KeyError) as exc:
            stats[ticker] = {'schema_error': str(exc)}
            blockers.append(f'{ticker}: schema_error')
            continue
        before.append(a); after.append(b); removed.append(c)
        blockers.extend(f'{ticker}: {x}' for x in stats[ticker]['blockers'])
        if stats[ticker]['after']['issue_counts']['extreme_adjusted_return_over_20pct']:
            warnings.append(f'{ticker}: rendements extrêmes à examiner, conservés')
    for name, chunks in [('anomalies_avant.csv', before), ('anomalies_apres.csv', after),
                         ('doublons_supprimes.csv', removed)]:
        if chunks:
            pd.concat(chunks, ignore_index=True).to_csv(reports/name, index=False, date_format='%Y-%m-%d')
        else:
            pd.DataFrame(columns=['Date','Ticker']).to_csv(reports/name,index=False)
    if len(frames) == 2:
        dates = {t:set(frames[t]['Date'].dropna()) for t in TICKERS}
        common = dates['TLT'] & dates['SPY']
        only_tlt = sorted(dates['TLT'] - dates['SPY'])
        only_spy = sorted(dates['SPY'] - dates['TLT'])
        sync = {'common_sessions': len(common), 'only_tlt': len(only_tlt), 'only_spy': len(only_spy),
                'only_tlt_dates': [x.date().isoformat() for x in only_tlt],
                'only_spy_dates': [x.date().isoformat() for x in only_spy]}
        if only_tlt or only_spy:
            blockers.append('synchronisation: séances non communes (vérifier la source)')
        if len(common) < 2:
            blockers.append('synchronisation: moins de deux séances communes')
    else:
        sync = None
    if source and source.get('mode') == 'update':
        expected = set(pd.to_datetime(source['expected_sessions']))
        for ticker in TICKERS:
            if ticker not in frames:
                continue
            observed = set(frames[ticker]['Date'].dropna())
            missing = sorted(expected - observed)
            unexpected = sorted(observed - expected)
            stats[ticker]['missing_market_sessions'] = [d.date().isoformat() for d in missing]
            stats[ticker]['unexpected_market_sessions'] = [d.date().isoformat() for d in unexpected]
            if missing or unexpected:
                blockers.append(f'{ticker}: calendrier de marché incomplet ou incohérent ({len(missing)} manquantes, {len(unexpected)} inattendues)')
    if not blockers:
        merged = synchronize(frames)
        if not np.isfinite(merged[['TLT_return','SPY_return']].iloc[1:].to_numpy()).all():
            blockers.append('rendements: calcul non fini')
    status = 'blocked' if blockers else ('review' if warnings else 'validated')
    result = {'status':status, 'source':source or {}, 'tickers':stats, 'synchronisation':sync,
              'blockers':blockers, 'warnings':warnings,
              'calendar_limitation':('Calendrier NYSE vérifié pour les deux actifs (y compris jours fériés).'
                if source and source.get('mode') == 'update' else
                'Sans calendrier vérifié pour cet import : une séance absente des deux actifs peut passer inaperçue.'),
              'policy':'Aucune imputation, aucun écrêtage; doublons identiques supprimés, conflits bloqués.',
              'outputs':{}}
    if not blockers:
        for ticker, frame in frames.items():
            frame.to_csv(reports/f'{ticker.lower()}_clean.csv',index=False,date_format='%Y-%m-%d')
        merged.to_csv(reports/'series_synchronisees.csv',index=False,date_format='%Y-%m-%d')
        plot_series(frames,reports/'coherence.png')
        result['outputs'] = {p.name:sha256(p) for p in reports.iterdir()
                             if p.name.endswith('_clean.csv') or p.name in ('coherence.png','series_synchronisees.csv')}
    (reports/'qualite.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    lines = ['# D02 — Nettoyage et prétraitement', '', f'Statut : **{status}**', '',
             '| Actif | Lignes avant | Lignes après | Signalées avant | Signalées après | Doublons supprimés |',
             '|---|---:|---:|---:|---:|---:|']
    for t, info in stats.items():
        if 'before' in info:
            lines.append(f"| {t} | {info['before']['rows']} | {info['after']['rows']} | "
                         f"{info['before']['flagged_rows']} | {info['after']['flagged_rows']} | "
                         f"{info['actions']['identical_duplicates_removed']} |")
    lines += ['', '## Blocages', *(f'- {x}' for x in blockers), *(['Aucun.'] if not blockers else []),
              '', '## Alertes', *(f'- {x}' for x in warnings), *(['Aucune.'] if not warnings else []),
              '', result['calendar_limitation'], result['policy'],
              '', 'Les rendements sont décimaux; le premier rendement est indéfini. Aucun scaler ni split ML en D02.',
              'Les exports sont absents en cas de blocage. En cas de statut review, vérifier les alertes avant entraînement.']
    (reports/'rapport_nettoyage.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return result


def read_market_csv(path: Path) -> pd.DataFrame:
    try:
        return pd.read_csv(path, float_precision='round_trip')
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeError) as exc:
        # Conserver une trace exploitable dans le rapport de schéma.
        return pd.DataFrame(columns=[f'CSV illisible : {exc}'])


def market_today() -> date:
    return datetime.now(ZoneInfo('America/New_York')).date()


# Wait for the daily bar to be finalized by the data provider.
DAILY_CLOSE_DELAY_MINUTES = 30

def market_data_end(now=None) -> date:
    """Exclusive download end; include today's NYSE session only after close + delay."""
    import pandas_market_calendars as mcal
    clock = pd.Timestamp(now if now is not None else datetime.now(timezone.utc))
    if clock.tzinfo is None:
        raise ValueError("Horodatage UTC obligatoire")
    today = market_today() if now is None else clock.tz_convert("America/New_York").date()
    schedule = mcal.get_calendar("NYSE").schedule(start_date=today, end_date=today)
    if len(schedule) and clock >= schedule.iloc[0].market_close + pd.Timedelta(minutes=DAILY_CLOSE_DELAY_MINUTES):
        return today + timedelta(days=1)
    return today


def expected_market_sessions(start='2018-01-01', end_exclusive=None) -> list[str]:
    import pandas_market_calendars as mcal
    end = date.fromisoformat(end_exclusive) if end_exclusive else market_data_end()
    if end <= date.fromisoformat(start):
        raise ValueError('Période invalide')
    schedule = mcal.get_calendar('NYSE').schedule(start_date=start, end_date=end-timedelta(days=1))
    return schedule.index.strftime('%Y-%m-%d').tolist()


def latest_live_report() -> Path | None:
    # Ne sélectionner que les acquisitions validées jusqu'à la dernière clôture disponible.
    expected = expected_market_sessions()
    if not expected:
        return None
    for folder in sorted((ROOT/'reports'/'D02').glob('*'), reverse=True):
        try:
            q = json.loads((folder/'qualite.json').read_text(encoding='utf-8'))
            if (q['status'] == 'validated' and q['source']['mode'] == 'update'
                    and q['source']['expected_sessions'] == expected
                    and sha256(folder/'series_synchronisees.csv') == q['outputs']['series_synchronisees.csv']):
                return folder
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


def run(args: argparse.Namespace) -> Path:
    """Acquisition/import ou ré-audit d'un snapshot, sans écraser les livrables historiques."""
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid4().hex[:8]
    reports = ROOT/'reports'/'D02'/stamp
    mode = args.mode
    if mode == 'update':
        args.start = '2018-01-01'
        args.end = market_data_end().isoformat()
        expected = expected_market_sessions(args.start,args.end)
        if not expected:
            raise RuntimeError('Aucune séance attendue')
    elif mode == 'download':
        args.end = args.end or market_today().isoformat()
    if mode == 'snapshot':
        folder = Path(args.snapshot).resolve()
        if not folder.is_dir():
            raise ValueError('Snapshot introuvable')
        frames = {t:read_market_csv(folder/f'{t.lower()}.csv') for t in TICKERS}
        source = {'mode':mode, 'snapshot':folder.name, 'files':{
            t:sha256(folder/f'{t.lower()}.csv') for t in TICKERS}}
    else:
        folder = ROOT/'data'/'snapshots'/stamp
        folder.mkdir(parents=True, exist_ok=False)
        frames = {}
        source = {'mode':mode,'snapshot':stamp,'acquired_at_utc':stamp.split('-')[0],
                  'source':'Yahoo Finance via yfinance' if mode in ('download','update') else 'CSV utilisateur',
                  'frequency':'daily','market_timezone':'America/New_York',
                  'start_inclusive':args.start if mode in ('download','update') else None,
                  'end_exclusive':args.end if mode in ('download','update') else None,'files':{}}
        if mode == 'update':
            source['expected_sessions'] = expected
            source['last_expected_session'] = expected[-1]
        for t in TICKERS:
            dest = folder/f'{t.lower()}.csv'
            if mode in ('download','update'):
                raw = download(t,args.start,args.end,raw_output=True)
                raw.reset_index().to_csv(dest,index=False)
            else:
                paths = getattr(args,'import_paths',None)
                original = Path(paths[t]) if paths else ROOT/'data'/'raw'/dest.name
                shutil.copyfile(original,dest)
            frames[t] = read_market_csv(dest)
            source['files'][t] = {'sha256':sha256(dest),'rows':len(frames[t]),'path':dest.name}
        (folder/'provenance.json').write_text(json.dumps(source,indent=2,ensure_ascii=False),encoding='utf-8')
    result = process_frames(frames,reports,source=source)
    print(f'D02 : {result["status"]} — {reports}')
    return reports


if __name__=='__main__':
    parser=argparse.ArgumentParser(description='D02: collecte, audit, nettoyage et prétraitement TLT/SPY')
    parser.add_argument('--mode',choices=['update','download','import','snapshot'],default='update')
    parser.add_argument('--snapshot',default=str(ROOT/'data/snapshots/20261119T182124Z'))
    parser.add_argument('--start',default='2018-01-01')
    parser.add_argument('--end',default=None,help='Date de fin exclusive (dernière séance complète en mode update)')
    path = run(parser.parse_args())
    if json.loads((path/'qualite.json').read_text(encoding='utf-8'))['status'] != 'validated':
        raise SystemExit(1)
