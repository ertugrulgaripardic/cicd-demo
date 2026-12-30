"""Tiny HTTP service used to demonstrate a CI/CD pipeline.

Endpoints:
    GET /health   -> {"status": "ok"}              (used by probes and smoke tests)
    GET /version  -> {"version": "<APP_VERSION>"}  (shows which build is running)
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = os.environ.get("APP_VERSION", "dev")


def build_response(path: str):
    """Return (status_code, payload) for a request path."""
    if path == "/health":
        return 200, {"status": "ok"}
    if path == "/version":
        return 200, {"version": VERSION}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = build_response(self.path.split("?")[0])
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # one line per request on stdout, easy to collect with kubectl logs
        print(f"{self.address_string()} {fmt % args}", flush=True)


def main():
    port = int(os.environ.get("PORT", "8080"))
    server = HTTPServer(("0.0.0.0", port), Handler)
    print(f"listening on :{port}, version {VERSION}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
