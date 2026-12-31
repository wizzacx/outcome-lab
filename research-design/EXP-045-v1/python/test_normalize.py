"""Black-box independent CLI tests of exact numeric representation."""
from pathlib import Path
import json
import subprocess
import sys
import unittest


CLI = Path(__file__).with_name("normalize.py")


class NormalizeTests(unittest.TestCase):
    def cli(self, data):
        completed = subprocess.run(
            [sys.executable, str(CLI)], input=data, capture_output=True, check=True
        )
        self.assertEqual(completed.stderr, b"")
        return completed.stdout

    def equals(self, token, value):
        self.assertEqual(json.loads(self.cli(token)), value)

    def test_integral_representations(self):
        for token, expected in (
            (b"2000.0", 2000), (b"2e3", 2000), (b"2E+3", 2000),
            (b"200000e-2", 2000), (b"-2.000", -2), (b"-0.00e+5", 0),
            (b"0e10000", 0), (b"0e-10000", 0), (b"0e+000000000010000", 0),
            (b"9007199254740991.000000000000000000000", 9007199254740991),
            (b"-9007199254740991.0", -9007199254740991),
            (b"90071992547409910000000000000000000000e-22", 9007199254740991),
        ):
            with self.subTest(token=token):
                self.equals(b'{"price":' + token + b"}", {"price": expected})

    def test_precision_traps_and_invalid_numbers(self):
        for token in (
            b"1.5", b"1.0000000000000000000000000000000000001",
            b"9007199254740991.000000000000000000001",
            b"9007199254740990.999999999999999999999",
            b"9007199254740992", b"-9007199254740992", b"9.007199254740992e15",
            b"1e5000", b"1e-5000", b"1e9999999999999999999999999999999999999",
            b"0e10001", b"0e-10001", b"0e9999999999999999999999999999999999999",
            b"NaN", b"Infinity", b"-Infinity", b"01", b"+1", b"2e", b"2.",
        ):
            with self.subTest(token=token):
                self.assertEqual(self.cli(b'{"price":' + token + b"}"), b"null\n")

    def test_recursive_and_unchanged_semantics(self):
        self.assertEqual(
            self.cli(b'{"z":[1.0,{"n":3e2,"b":true,"s":"1.0","nil":null,"f":false}],"a":"hold"}'),
            b'{"a":"hold","z":[1,{"b":true,"f":false,"n":300,"nil":null,"s":"1.0"}]}\n',
        )
        self.equals(b'{"nested":[{"n":1.1}]}', None)
        self.equals(b'{"nested":{"n":9007199254740992}}', None)

    def test_duplicate_members(self):
        for data in (
            b'{"a":1,"a":2}', b'{"x":{"a":1,"a":2}}',
            br'{"x":[{"a":1,"\u0061":2}]}',
        ):
            with self.subTest(data=data):
                self.equals(data, None)

    def test_malformed_or_non_object(self):
        for data in (b"", b"null", b"[]", b"1", b"true", b'"s"', b'{"x":}', b"{} {}", b'{"x":"\xff"}'):
            with self.subTest(data=data):
                self.equals(data, None)

    def test_input_limit(self):
        data = b'{"text":"' + b"x" * (65536 - 11) + b'"}'
        self.assertEqual(len(data), 65536)
        self.assertEqual(self.cli(data), data + b"\n")
        self.assertEqual(self.cli(data + b" "), b"null\n")

    def test_depth_bound(self):
        def nested(containers):
            return b'{"n":' + b"[" * (containers - 1) + b"1" + b"]" * (containers - 1) + b"}"
        self.assertNotEqual(self.cli(nested(64)), b"null\n")
        self.assertEqual(self.cli(nested(65)), b"null\n")
        self.assertEqual(self.cli(nested(2000)), b"null\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
