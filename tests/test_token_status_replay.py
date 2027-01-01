"""Regression check: the interactive evidence view must not invent results."""
import importlib.util
import json
import unittest
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('token_status_update',ROOT/'tools/token_status_update.py')
report=importlib.util.module_from_spec(spec);spec.loader.exec_module(report)
class ReplayParser(HTMLParser):
    def __init__(self):
        super().__init__();self.case=None;self.arm=None;self.decisions={};self.labels=[]
    def handle_starttag(self,tag,attrs):
        at=dict(attrs)
        if 'data-scenario' in at:self.case=at['data-scenario']
        if 'data-arm' in at:self.arm=at['data-arm']
        if 'data-decision' in at:self.decisions[(self.case,self.arm)]=at['data-decision']
        if tag=='option':self.labels.append(at['value'])
class TokenStatusReplayTest(unittest.TestCase):
    def test_replay_matches_both_recorded_runs(self):
        html=report.render();p=ReplayParser();p.feed(html)
        self.assertEqual(len(p.labels),6)
        self.assertEqual(len(p.decisions),24)
        for directory in ('results','results-repeat'):
            path=ROOT/'research-design/token-status-list'/directory/'raw.json'
            raw=json.loads(path.read_text())['rows']
            for row in raw:
                if row['name'] in p.labels:
                    self.assertEqual(p.decisions[(row['name'],row['arm'])],row['decision'])
    def test_published_html_is_deterministic(self):
        self.assertEqual((ROOT/'site/update-token-status-2027-01-01.html').read_text(),report.render())
    def test_stale_allow_and_outage_preserved(self):
        data={s['key']:{r['arm']:r for r in s['rows']} for s in report.replay_data()}
        self.assertEqual(data['revoked-published-before-fetch-ttl']['fetch-ttl']['decision'],'allow')
        self.assertEqual(data['revoked-published-before-fetch-ttl']['iat-ttl']['decision'],'deny')
        self.assertEqual(data['revoked-unpublished']['iat-ttl']['decision'],'allow')
        self.assertEqual(data['outage-after-ttl']['iat-ttl']['decision'],'hold')
        self.assertEqual(data['outage-within-cache']['iat-ttl']['decision'],'allow')
if __name__=='__main__':unittest.main()
