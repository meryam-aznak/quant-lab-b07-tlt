"""D02: cas synthétiques et non-régression, exécutables avec unittest ou pytest."""
import tempfile
from argparse import Namespace
from unittest.mock import patch
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import ROOT, clean_frame, normalize, process_frames, synchronize, read_market_csv, run


def sample():
    return pd.DataFrame({
        'Date':['2024-01-02','2024-01-03','2024-01-04'],
        'Open':[100.,101.,102.], 'High':[102.,103.,104.],
        'Low':[99.,100.,101.], 'Close':[101.,102.,103.],
        'Adj Close':[100.,101.,102.], 'Volume':[1000,1100,1200]})


class CleaningTests(unittest.TestCase):
    def process(self, tlt, spy):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name)/'reports'
        result = process_frames({'TLT':tlt,'SPY':spy},path)
        return result,path

    def test_clean_data_unchanged(self):
        raw = sample()
        clean, info, *_ = clean_frame(raw,'TLT')
        pd.testing.assert_frame_equal(clean,normalize(raw,'TLT'))
        self.assertEqual(info['actions']['identical_duplicates_removed'],0)
        self.assertFalse(info['actions']['chronological_sort_needed'])
        self.assertFalse(info['blockers'])

    def test_safe_recovery_and_idempotence(self):
        raw = pd.concat([sample().iloc[::-1],sample().iloc[[0]]],ignore_index=True)
        clean,info,_,_,removed = clean_frame(raw,'TLT')
        pd.testing.assert_frame_equal(clean,normalize(sample(),'TLT'))
        self.assertEqual(len(removed),1)
        self.assertEqual(info['before']['issue_counts']['duplicate_date'],2)
        self.assertTrue(info['actions']['chronological_sort_needed'])
        again,info2,*_ = clean_frame(clean,'TLT')
        pd.testing.assert_frame_equal(again,clean)
        self.assertEqual(info2['actions']['identical_duplicates_removed'],0)

    def test_conflicting_duplicate_blocks(self):
        conflict = sample().iloc[[0]].copy()
        conflict['Volume'] = 9999
        result,path = self.process(pd.concat([sample(),conflict]),sample())
        self.assertEqual(result['status'],'blocked')
        self.assertIn('TLT: duplicate_date',result['blockers'])
        self.assertFalse((path/'series_synchronisees.csv').exists())

    def test_invalid_data_blocked(self):
        for col,value,flag in [
            ('Adj Close',None,'missing_numeric'),('Open','oops','missing_numeric'),
            ('Volume',np.inf,'nonfinite_numeric'),('Close',0,'nonpositive_price'),
            ('Volume',-5,'negative_volume'),('High',90,'ohlc_inconsistent'),
            ('Date','not a date','invalid_date'),('Date','2024-01-06','weekend_date')]:
            with self.subTest(flag=flag):
                raw = sample(); raw[col] = raw[col].astype(object); raw.loc[0,col] = value
                result,path = self.process(raw,sample())
                self.assertIn(f'TLT: {flag}',result['blockers'])
                self.assertFalse((path/'tlt_clean.csv').exists())

    def test_invalid_schema_blocked(self):
        result,path = self.process(sample().drop(columns='Adj Close'), sample())
        self.assertEqual(result['status'],'blocked')
        self.assertIn('schema_error',result['tickers']['TLT'])
        self.assertTrue((path/'qualite.json').exists())

    def test_unmatched_session_blocks(self):
        result,path = self.process(sample().iloc[1:],sample())
        self.assertEqual(result['status'],'blocked')
        self.assertEqual(result['synchronisation']['only_spy'],1)
        self.assertFalse((path/'series_synchronisees.csv').exists())

    def test_real_outlier_preserved_for_review(self):
        raw = sample(); raw.loc[1,'Adj Close']=150.
        result,path = self.process(raw,sample())
        self.assertEqual(result['status'],'review')
        self.assertEqual(pd.read_csv(path/'tlt_clean.csv')['Adj Close'].iloc[1],150.)

    def test_causal_returns_and_first_nan(self):
        tlt=normalize(sample(),'TLT'); spy=normalize(sample(),'SPY')
        original=synchronize({'TLT':tlt,'SPY':spy})
        tlt.loc[2,'Adj Close']=200
        revised=synchronize({'TLT':tlt,'SPY':spy})
        pd.testing.assert_frame_equal(original.iloc[:2],revised.iloc[:2])
        self.assertTrue(np.isnan(original.loc[0,'TLT_return']))
        self.assertAlmostEqual(original.loc[1,'TLT_return'],.01)

    def test_timezone_preserves_market_date(self):
        raw=sample()
        raw['Date']=['2024-03-08 00:00:00-05:00','2024-03-11 00:00:00-04:00','2024-03-12 00:00:00-04:00']
        self.assertEqual(normalize(raw,'TLT').Date.dt.strftime('%Y-%m-%d').tolist(),
                         ['2024-03-08','2024-03-11','2024-03-12'])

    def test_import_preserves_raw_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            sources=root/'incoming'
            sources.mkdir()
            paths={t:sources/f'{t.lower()}.csv' for t in ('TLT','SPY')}
            for file in paths.values():
                sample().to_csv(file,index=False)
            with patch('src.data.ROOT',root):
                report=run(Namespace(mode='import',start=None,end=None,import_paths=paths))
            snapshots=list((root/'data/snapshots').iterdir())
            self.assertEqual(len(snapshots),1)
            for t, file in paths.items():
                self.assertEqual(file.read_bytes(),(snapshots[0]/file.name).read_bytes())
            self.assertTrue((report/'series_synchronisees.csv').is_file())

    def test_original_snapshot_regression(self):
        folder=ROOT/'data/snapshots/20261119T182124Z'
        frames={t:read_market_csv(folder/f'{t.lower()}.csv') for t in ('TLT','SPY')}
        result,path=self.process(frames['TLT'],frames['SPY'])
        self.assertEqual(result['status'],'validated')
        for t in frames:
            self.assertEqual(result['tickers'][t]['after']['rows'],2220)
            self.assertEqual(result['tickers'][t]['actions']['identical_duplicates_removed'],0)
            pd.testing.assert_frame_equal(read_market_csv(path/f'{t.lower()}_clean.csv'),
                                          frames[t])
        old=pd.read_csv(ROOT/'reports/20261119T182124Z/series_synchronisees.csv',float_precision='round_trip')
        new=pd.read_csv(path/'series_synchronisees.csv',float_precision='round_trip')
        pd.testing.assert_frame_equal(old,new,check_exact=False,rtol=1e-12,atol=1e-12)


if __name__ == '__main__':
    unittest.main()
