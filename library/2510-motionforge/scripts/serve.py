"""Static server with no caching.

The built-in http.server lets the browser cache JS modules heuristically, so
edits to the timeline/scene sometimes don't show after a normal reload.
Cache-Control: no-store forces a fresh fetch every time.

Use:  python scripts/serve.py   (port 5178)
Only needed when working with local modules; the shipped single-file index.html
opens fine by double-click (file://).
"""
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5178


class NoCacheHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *args):
        pass  # quiet


if __name__ == '__main__':
    print(f'serving on http://127.0.0.1:{PORT} (no-store)')
    ThreadingHTTPServer(('127.0.0.1', PORT), NoCacheHandler).serve_forever()
