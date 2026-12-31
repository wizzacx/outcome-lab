"""HTTP entrypoint checks, with disposable operator-private state."""
import hashlib
import hmac
import json
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent


def main():
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / "operator.sqlite"
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        server = subprocess.Popen([sys.executable, str(ROOT / "service.py"), "--port", str(port), "--db", str(db)])
        def call(path, data=None):
            body = data if isinstance(data, bytes) else json.dumps(data).encode() if data is not None else None
            with urlopen(Request(f"http://127.0.0.1:{port}{path}", data=body, headers={"Content-Type": "application/json"}), timeout=5) as response:
                return json.load(response)
        try:
            for _ in range(100):
                try:
                    assert call("/health")["status"] == "ok"
                    break
                except OSError:
                    if server.poll() is not None:
                        raise RuntimeError("service exited")
                    time.sleep(.05)
            else:
                raise RuntimeError("service not ready")
            records = {
                "v1": {"equipment": "r-001", "starts": "2027-01-01T01:00:00+01:00", "ends": "2027-01-01T02:00:00+01:00", "price_cents": 100, "ccy": "CAD", "operation": "hold"},
                "v2": {"asset": "r-001", "from": "2027-01-01T00:00:00Z", "to": "2027-01-01T01:00:00Z", "price_minor": 100, "currency": "CAD", "verb": "reserve-slot"},
            }
            for version, record in records.items():
                profile = json.loads((ROOT / f"profile_{version}.json").read_text())
                fields = profile["fields"]
                for mode in ("direct", "profile"):
                    req = {"mode": mode, "version": version, "record": record, "profile": profile}
                    expected = {"status": "mapped", "terms": {"action": "reserve", "resource": "r-001", "start": "2027-01-01T00:00:00Z", "end": "2027-01-01T01:00:00Z", "currency": "CAD", "minor": 100}}
                    assert call("/map", req) == expected
                    for field, value in (("action", "pickup"), ("minor", True), ("minor", 1.0), ("minor", -1), ("minor", 2**53), ("start", "2027-01-01T01:00:00"), ("start", "2027-01-01T01:00:00+14:01"), ("start", "2027-01-01T01:00:00.1Z"), ("start", "2027-02-29T01:00:00Z"), ("start", "2027-01-01T01:00:00Z"), ("resource", "invalid@r"), ("currency", "USD")):
                        changed = {**record, fields[field]: value}
                        assert call("/map", {**req, "record": changed}) == {"status": "hold"}, (version, mode, field, value)
                    assert call("/map", {**req, "record": {**record, "extra": 1}}) == {"status": "hold"}
                    missing = dict(record)
                    del missing[fields["start"]]
                    assert call("/map", {**req, "record": missing}) == {"status": "hold"}
                    if mode == "profile":
                        tampered = {**profile, "action_value": "pickup"}
                        assert call("/map", {**req, "profile": tampered}) == {"status": "hold"}
            # Raw duplicate-key body must not silently select an arbitrary value.
            raw = b'{"mode":"direct","mode":"profile","version":"v1","record":{}}'
            assert call("/map", raw) == {"status": "hold"}
            for notation in (b"1.0", b"1e0", b"1E+0"):
                raw_number = json.dumps({"mode": "direct", "version": "v1", "record": records["v1"]}).encode().replace(b'"price_cents": 100', b'"price_cents": ' + notation)
                assert call("/map", raw_number) == {"status": "hold"}, notation
            counts = call("/events")
            assert counts == {"mapped": 4, "hold": 62, "total": 66}, counts
            key = db.with_name(db.name + ".key").read_bytes()
            assert len(key) == 32
            with sqlite3.connect(db) as connection:
                rows = connection.execute("SELECT request_sha256, record_json, mac FROM events").fetchall()
                assert len(rows) == counts["total"]
                assert any(digest == hashlib.sha256(raw).hexdigest() for digest, _, _ in rows)
                for digest, payload, mac in rows:
                    assert hmac.compare_digest(mac, hmac.new(key, f"{digest}:{payload}".encode(), hashlib.sha256).hexdigest())
            print(json.dumps({"http_events": counts, "private_log_macs_verified": len(rows)}, sort_keys=True))
        finally:
            server.terminate()
            server.wait(timeout=5)


if __name__ == "__main__":
    main()
