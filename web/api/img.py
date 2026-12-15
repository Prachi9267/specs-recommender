import os, sys, urllib.parse
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(__file__))
import _shop


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        try:
            code, ctype, body = _shop.image(q.get("url", [""])[0])
        except Exception as e:
            code, ctype, body = 502, "text/plain", type(e).__name__.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "public, s-maxage=604800, max-age=86400" if code == 200 else "no-store")
        self.end_headers()
        self.wfile.write(body)
