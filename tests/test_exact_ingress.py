"""Reusable integer profile boundary; no change to general JSON/JCS parsing."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"infrastructure"))
from exact_ingress import normalize_request
class ExactIngress(unittest.TestCase):
    def test_integral_forms(self):
        for raw in (b'{"x":2000}',b'{"x":2000.0}',b'{"x":2e3}',b'{"x":2.000e3}'):
            self.assertEqual(normalize_request(raw),{"x":2000})
    def test_ambiguous_or_inexact(self):
        for raw in (b'{"x":2000.00000000000000000001}',b'{"x":9007199254740992}',b'{"x":1,"\\u0078":2}',b'{"x":"\\ud800"}',b'{"\\udfff":1}',b'{"x":1e10001}',b'{"x":NaN}'):
            self.assertIsNone(normalize_request(raw),raw)
    def test_strings_and_boolean_not_consent(self):
        self.assertEqual(normalize_request(b'{"x":true,"s":"2000.0","u":"\\ud83d\\ude00"}'),{"x":True,"s":"2000.0","u":"😀"})
if __name__=="__main__":unittest.main()
