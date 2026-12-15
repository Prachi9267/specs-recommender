"""Run the site locally with the photo functions:  python3 dev_server.py  then open http://localhost:8000"""
import os, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "api"))
import preview, img  # noqa: E402

ROUTES = {"/api/preview": preview.handler, "/api/img": img.handler}


class Dev(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def do_GET(self):
        h = ROUTES.get(self.path.split("?")[0])
        if h:
            return h.do_GET(self)
        return super().do_GET()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Frame finder running at http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Dev).serve_forever()
