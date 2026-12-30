import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

from app.app import Handler, build_response


class BuildResponseTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(build_response("/health"), (200, {"status": "ok"}))

    def test_version_has_value(self):
        status, payload = build_response("/version")
        self.assertEqual(status, 200)
        self.assertIn("version", payload)

    def test_unknown_path(self):
        status, _ = build_response("/nope")
        self.assertEqual(status, 404)


class ServerTests(unittest.TestCase):
    """Starts the real server on a free port and calls it over HTTP."""

    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        url = f"http://127.0.0.1:{self.port}{path}"
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def test_health_over_http(self):
        self.assertEqual(self.get("/health"), (200, {"status": "ok"}))

    def test_not_found_over_http(self):
        self.assertEqual(self.get("/missing")[0], 404)


if __name__ == "__main__":
    unittest.main()
