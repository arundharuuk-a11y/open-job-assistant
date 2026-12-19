import http.client
import json
import threading
import unittest
from app import make_server

class LocalServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def request(self, method, path, data=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            conn.request(method, path, body=data, headers=headers or {})
            response = conn.getresponse()
            return response.status, response.read(), dict(response.getheaders())
        finally:
            conn.close()

    def test_static_and_headers(self):
        status, body, headers = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"Open Job Assistant", body)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        self.assertEqual(self.request("GET", "/app.js")[0], 200)
        self.assertEqual(self.request("GET", "/styles.css")[0], 200)

    def test_url_query_and_index_alias(self):
        for path in ("/?source=link", "/index.html", "/index.html?source=link", "/app.js?version=1"):
            with self.subTest(path=path):
                self.assertEqual(self.request("GET", path)[0], 200)
        self.assertEqual(self.request("GET", "/matcher.py?source=link")[0], 404)

    def test_no_arbitrary_file_access(self):
        self.assertEqual(self.request("GET", "/matcher.py")[0], 404)

    def test_match_endpoint(self):
        status, body, _ = self.request("POST", "/api/match", json.dumps({"cv":"Excel", "description":"Excel, SQL"}), {"Content-Type":"application/json"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["score"], 50)

    def test_cross_origin(self):
        self.assertEqual(self.request("POST", "/api/match", "{}", {"Content-Type":"application/json", "Origin":"https://example.com"})[0], 403)

    def test_wrong_host(self):
        self.assertEqual(self.request("GET", "/", headers={"Host":"example.com"})[0], 403)

    def test_invalid_json(self):
        self.assertEqual(self.request("POST", "/api/match", "{", {"Content-Type":"application/json"})[0], 400)

    def test_invalid_type(self):
        self.assertEqual(self.request("POST", "/api/match", "[]", {"Content-Type":"application/json"})[0], 400)

    def test_wrong_content_type(self):
        self.assertEqual(self.request("POST", "/api/match", "{}", {"Content-Type":"text/plain"})[0], 415)
