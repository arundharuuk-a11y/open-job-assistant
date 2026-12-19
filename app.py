"""Run the local-only Open Job Assistant web app using Python's standard library."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from matcher import analyze

STATIC = Path(__file__).resolve().parent / "static"
ROUTES = {"/": ("index.html", "text/html"), "/index.html": ("index.html", "text/html"), "/styles.css": ("styles.css", "text/css"), "/app.js": ("app.js", "application/javascript")}
MAX_BODY = 512_000

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Do not record requests or CV data.
        return

    def send_bytes(self, status, payload, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(payload)

    def send_json(self, status, data):
        self.send_bytes(status, json.dumps(data).encode("utf-8"), "application/json")

    def local_host(self):
        port = self.server.server_port
        return self.headers.get("Host") in {f"127.0.0.1:{port}", f"localhost:{port}"}

    def do_GET(self):
        if not self.local_host():
            return self.send_json(403, {"error": "Localhost access only."})
        path = self.path.partition("?")[0]
        if path not in ROUTES:
            return self.send_json(404, {"error": "Not found."})
        filename, content_type = ROUTES[path]
        self.send_bytes(200, (STATIC / filename).read_bytes(), content_type)

    def do_POST(self):
        if not self.local_host():
            return self.send_json(403, {"error": "Localhost access only."})
        if self.path.partition("?")[0] != "/api/match":
            return self.send_json(404, {"error": "Not found."})
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + self.headers.get("Host", ""):
            return self.send_json(403, {"error": "Cross-origin requests are not allowed."})
        if self.headers.get_content_type() != "application/json":
            return self.send_json(415, {"error": "Use application/json."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                return self.send_json(413, {"error": "Request is too large or empty."})
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Use a JSON object.")
            result = analyze(data.get("cv"), data.get("description"))
        except (ValueError, UnicodeError) as exc:
            return self.send_json(400, {"error": str(exc)})
        self.send_json(200, result)

def make_server(port=8765):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with make_server(args.port) as server:
        print(f"Open Job Assistant: http://127.0.0.1:{server.server_port} (Ctrl+C to stop)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
