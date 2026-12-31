#!/usr/bin/env python3
"""Independent Python HTTP mapping operator; local lab, not actual booking."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import direct_v1
import direct_v2
from declarative import translate
from validation import Invalid, canonicalize

HOLD = {"status": "hold"}
DIRECT = {"v1": direct_v1.translate, "v2": direct_v2.translate}
MAX_BODY = 65536


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Invalid("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise Invalid("nonfinite JSON number")


def json_bytes(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, ensure_ascii=True).encode()


def decide(request):
    try:
        if not isinstance(request, dict) or not {"mode", "version", "record"} <= request.keys() <= {"mode", "version", "record", "profile"}:
            raise Invalid("request fields")
        mode, version = request["mode"], request["version"]
        if not isinstance(version, str) or version not in DIRECT:
            raise Invalid("version")
        if mode == "direct":
            terms = DIRECT[version](request["record"])
        elif mode == "profile":
            terms = translate(version, request["record"], request.get("profile"))
        else:
            raise Invalid("mode")
        return {"status": "mapped", "terms": canonicalize(terms)}
    except Invalid:
        return HOLD


class Operator:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        key_path = self.path.with_name(self.path.name + ".key")
        try:
            fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(fd, "wb") as stream:
                stream.write(secrets.token_bytes(32))
        self.key = key_path.read_bytes()
        if len(self.key) != 32:
            raise ValueError("invalid operator log key")
        with self.connect() as database:
            database.execute("CREATE TABLE IF NOT EXISTS events (event_id INTEGER PRIMARY KEY, request_sha256 TEXT NOT NULL, status TEXT NOT NULL, record_json TEXT NOT NULL, mac TEXT NOT NULL)")
        os.chmod(self.path, 0o600)

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def record(self, raw, response):
        request_hash = hashlib.sha256(raw).hexdigest()
        payload = json_bytes(response).decode()
        mac = hmac.new(self.key, f"{request_hash}:{payload}".encode(), hashlib.sha256).hexdigest()
        with self.connect() as database:
            database.execute("INSERT INTO events (request_sha256, status, record_json, mac) VALUES (?, ?, ?, ?)", (request_hash, response["status"], payload, mac))

    def totals(self):
        with self.connect() as database:
            counts = dict(database.execute("SELECT status, count(*) FROM events GROUP BY status").fetchall())
        return {"mapped": counts.get("mapped", 0), "hold": counts.get("hold", 0), "total": sum(counts.values())}


class Handler(BaseHTTPRequestHandler):
    def reply(self, payload, status=200):
        body = json_bytes(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.reply({"status": "ok", "operator": "python"})
        elif self.path == "/events":
            self.reply(self.server.operator.totals())
        else:
            self.reply({"status": "not-found"}, 404)

    def do_POST(self):
        if self.path != "/map":
            self.reply({"status": "not-found"}, 404)
            return
        raw = b""
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                raise Invalid("body length")
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"), object_pairs_hook=object_pairs, parse_constant=reject_constant)
            response = decide(data)
        except (ValueError, UnicodeError, RecursionError):
            response = HOLD
        try:
            self.server.operator.record(raw, response)
        except sqlite3.Error:
            # Never acknowledge a mapping that the private journal did not save.
            self.reply(HOLD, 503)
            return
        self.reply(response)

    def log_message(self, *_args):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--db", required=True)
    args = parser.parse_args()
    operator = Operator(args.db)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    server.operator = operator
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
