import json, os, sys, urllib.parse
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(__file__))
import _shop


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        try:
            code, data = _shop.preview(q.get("url", [""])[0])
        except Exception as e:
            code, data = 502, {"error": type(e).__name__}
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "public, s-maxage=604800, max-age=86400" if code == 200 else "no-store")
        self.end_headers()
        self.wfile.write(body)
