"""Onlayn (artifact) xostingni taqlid qiluvchi test serveri: index fragmentini HTML qobigʻi bilan oʻraydi,
qatʼiy CSP qoʻyadi (tashqi rasmlar bloklanadi) va papka havolalarini (/) ochmaydi.

Ishlatish: python3 tests/serve_online.py online 8820
"""
import http.server, sys, os
ROOT = sys.argv[1]; PORT = int(sys.argv[2])
SKEL = ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
        '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
        'body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>')
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: blob:; connect-src 'self'; frame-src 'none'")
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Content-Security-Policy", CSP); super().end_headers()
    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            body = (SKEL + open(os.path.join(ROOT, "index.html"), encoding="utf-8").read() + "</body></html>").encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        elif path.endswith("/"):
            self.send_error(404)   # papka havolasi ishlamaydi deb faraz qilamiz (eng qatʼiy holat)
        else:
            super().do_GET()
http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
