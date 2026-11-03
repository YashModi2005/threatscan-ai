import os
import sys
import json
import urllib.request
import urllib.error
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 5200
BACKEND_URL = "http://127.0.0.1:8500"
DIST_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")

class ThreatScanStaticAndProxyHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIST_DIR, **kwargs)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/api/"):
            self.proxy_request("GET")
        else:
            # SPA Fallback: if file doesn't exist, serve index.html
            file_path = os.path.join(DIST_DIR, self.path.lstrip("/").split("?")[0])
            if not os.path.exists(file_path) and not os.path.isdir(file_path):
                self.path = "/index.html"
            super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/"):
            self.proxy_request("POST")
        else:
            self.send_error(405, "Method Not Allowed")

    def do_DELETE(self):
        if self.path.startswith("/api/"):
            self.proxy_request("DELETE")
        else:
            self.send_error(405, "Method Not Allowed")

    def proxy_request(self, method):
        target = f"{BACKEND_URL}{self.path}"
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length > 0 else None

        req = urllib.request.Request(target, data=body, method=method)
        for k, v in self.headers.items():
            if k.lower() not in ["host", "content-length"]:
                req.add_header(k, v)

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
                self.send_response(resp.status)
                for header, value in resp.getheaders():
                    if header.lower() not in ["server", "date", "transfer-encoding", "content-length"]:
                        self.send_header(header, value)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            for header, value in e.headers.items():
                if header.lower() not in ["server", "date", "transfer-encoding", "content-length"]:
                    self.send_header(header, value)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            err_body = json.dumps({"detail": f"Backend communication error: {str(e)}"}).encode()
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(err_body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(err_body)

if __name__ == "__main__":
    if not os.path.exists(DIST_DIR):
        print(f"Error: {DIST_DIR} not found. Please run 'npm run build' first.")
        sys.exit(1)
    print(f"ThreatScan AI Fallback Server running on http://0.0.0.0:{PORT}")
    print(f"Serving UI from: {DIST_DIR}")
    print(f"Proxying /api/* -> {BACKEND_URL}")
    server = HTTPServer(("0.0.0.0", PORT), ThreatScanStaticAndProxyHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
