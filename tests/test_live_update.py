"""Tests hors réseau : actualisation jusqu'à la dernière séance attendue."""
import argparse
import json
from datetime import date
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pandas as pd
from src.data import run, latest_live_report
from src import market_context
from src import data

def raw(dates):
    return pd.DataFrame({'Date':dates,'Open':100.,'High':101.,'Low':99.,'Close':100.,
                         'Adj Close':100.,'Volume':1000})

class LiveUpdateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for module in ('src.data.ROOT','src.market_context.ROOT'):
            p=patch(module,self.root); p.start(); self.addCleanup(p.stop)
        p=patch('src.data.market_today',return_value=date(2026,12,26)); p.start(); self.addCleanup(p.stop)
        self.sessions=['2026-12-23','2026-12-24']
        p=patch('src.data.expected_market_sessions',return_value=self.sessions)
        self.calendar=p.start(); self.addCleanup(p.stop)

    def update(self, tlt, spy):
        with patch('src.data.download',side_effect=[tlt,spy]) as downloader:
            path=run(argparse.Namespace(mode='update'))
            self.assertEqual(downloader.call_args_list[0].args[1:],('2018-01-01','2026-12-26'))
        return path,json.loads((path/'qualite.json').read_text())

    def test_latest_completed_session(self):
        p,q=self.update(raw(self.sessions),raw(self.sessions))
        self.assertEqual(q['status'],'validated')
        self.assertEqual(q['source']['last_expected_session'],'2026-12-24')
        self.assertEqual(latest_live_report(),p)
        with patch.dict('os.environ',{'QUANT_DATA_MODE':'live'},clear=True):
            csv,output=market_context.context()
        self.assertEqual(csv,p/'series_synchronisees.csv')
        self.assertEqual(output,self.root/'reports'/'live'/p.name)

    def test_missing_in_both_blocks(self):
        p,q=self.update(raw(self.sessions[:1]),raw(self.sessions[:1]))
        self.assertEqual(q['status'],'blocked')
        self.assertNotEqual(latest_live_report(),p)
        self.assertFalse((p/'series_synchronisees.csv').exists())

    def test_future_observation_blocks(self):
        p,q=self.update(raw(self.sessions+['2026-12-28']),raw(self.sessions+['2026-12-28']))
        self.assertEqual(q['status'],'blocked')

    def test_stale_or_failed_data_never_selected(self):
        p,q=self.update(raw(self.sessions),raw(self.sessions))
        self.calendar.return_value=self.sessions+['2026-12-28']
        self.assertIsNone(latest_live_report())

if __name__=='__main__':
    unittest.main()
