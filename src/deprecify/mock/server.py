"""A mock of an API from its OpenAPI document (JSON): `python server.py openapi.json 4010`.
Each operation answers with an example of its success response, or 400 when a required
parameter or body field is missing. Standard library only: it runs in the test sandbox as is.
With DEPRECIFY_MOCK_LOG set, each request is appended to that file as one JSON line (its
operation, status, what it lacked, and whether it's deprecated), for the agent check.
"""

from __future__ import annotations

import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

try:
    from checks import missing  # run as a file inside the sandbox
    from synth import response
except ImportError:
    from deprecify.mock.checks import missing
    from deprecify.mock.synth import response

METHODS = ("get", "put", "post", "delete", "patch")


def routes(document: dict) -> list[tuple[str, re.Pattern, str, dict, dict]]:
    """(METHOD, path pattern, path, path item, operation), literal paths before templated ones."""
    found = []
    for path, item in (document.get("paths") or {}).items():
        pattern = re.compile("^" + re.sub(r"\\{[^}]+\\}", "[^/]+", re.escape(path)) + "/?$")
        for method in METHODS:
            if isinstance(item, dict) and isinstance(item.get(method), dict):
                found.append((method.upper(), pattern, path, item, item[method]))
    return sorted(found, key=lambda row: row[2].count("{"))


def prefixes(document: dict) -> list[str]:
    """The servers' base paths, such as "/v1", longest first."""
    paths = {urlsplit(s.get("url", "")).path.rstrip("/") for s in document.get("servers") or []}
    return sorted((p for p in paths if p), key=len, reverse=True)


def record(operation: str, status: int, gaps: list[str], deprecated: bool) -> None:
    """One line in DEPRECIFY_MOCK_LOG, when it's set."""
    path = os.environ.get("DEPRECIFY_MOCK_LOG")
    if path:
        line = {"operation": operation, "status": status, "missing": gaps, "deprecated": deprecated}
        with open(path, "a", encoding="utf-8") as log:
            log.write(json.dumps(line) + "\n")


def make(document: dict):
    table, bases = routes(document), prefixes(document)

    class Handler(BaseHTTPRequestHandler):
        def answer(self) -> None:
            path = urlsplit(self.path).path
            for base in bases:
                if path.startswith(base + "/"):
                    path = path[len(base) :]
                    break
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            query = parse_qs(urlsplit(self.path).query)
            for method, pattern, template, item, operation in table:
                if method == self.command and pattern.match(path):
                    gaps = missing(item, operation, document, query, raw)
                    status, body = response(operation, document)
                    if gaps:
                        status, body = 400, {"error": {"message": "missing " + ", ".join(gaps)}}
                    record(f"{method} {template}", status, gaps, operation.get("deprecated", False))
                    return self.send(status, body)
            record(f"{self.command} {path}", 404, [], False)
            self.send(404, {"error": {"message": f"the spec has no {self.command} {path}"}})

        def send(self, status: int, body) -> None:
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = answer

        def log_message(self, *args) -> None:  # quiet: the tests' output is what matters
            pass

    return Handler


def serve(spec: str, port: int, host: str = "127.0.0.1") -> ThreadingHTTPServer:
    with open(spec, encoding="utf-8") as file:
        document = json.load(file)
    return ThreadingHTTPServer((host, port), make(document))


if __name__ == "__main__":
    serve(sys.argv[1], int(sys.argv[2])).serve_forever()
