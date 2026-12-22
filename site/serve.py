import http.server, os, sys
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8877
class NoStore(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        super().end_headers()
os.chdir(os.path.dirname(os.path.abspath(__file__)))
print(f'Serving on http://127.0.0.1:{PORT}/ (no-store)')
http.server.ThreadingHTTPServer(('127.0.0.1', PORT), NoStore).serve_forever()
