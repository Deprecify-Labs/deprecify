"""A mock of an API from its OpenAPI document (JSON): each operation answers with an example
of its success response. Standard library only, so it runs in the test sandbox as it is.

    python server.py openapi.json 4010
"""

from __future__ import annotations

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

try:
    from synth import response  # run as a file inside the sandbox
except ImportError:
    from deprecify.mock.synth import response

METHODS = ("get", "put", "post", "delete", "patch")


def routes(document: dict) -> list[tuple[str, re.Pattern, dict]]:
    """(METHOD, path pattern, operation), literal paths before templated ones."""
    found = []
    for path, item in (document.get("paths") or {}).items():
        pattern = re.compile("^" + re.sub(r"\\{[^}]+\\}", "[^/]+", re.escape(path)) + "/?$")
        for method in METHODS:
            if isinstance(item, dict) and isinstance(item.get(method), dict):
                found.append((method.upper(), pattern, item[method], path.count("{")))
    return [(m, p, op) for m, p, op, _ in sorted(found, key=lambda r: r[3])]


def prefixes(document: dict) -> list[str]:
    """The servers' base paths, such as "/v1", longest first."""
    paths = {urlsplit(s.get("url", "")).path.rstrip("/") for s in document.get("servers") or []}
    return sorted((p for p in paths if p), key=len, reverse=True)


def make(document: dict):
    table, bases = routes(document), prefixes(document)

    class Handler(BaseHTTPRequestHandler):
        def answer(self) -> None:
            path = urlsplit(self.path).path
            for base in bases:
                if path.startswith(base + "/"):
                    path = path[len(base) :]
                    break
            length = int(self.headers.get("Content-Length") or 0)
            self.rfile.read(length)  # the request body isn't checked
            for method, pattern, operation in table:
                if method == self.command and pattern.match(path):
                    status, body = response(operation, document)
                    return self.send(status, body)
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
