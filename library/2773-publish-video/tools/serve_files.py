#!/usr/bin/env python3
"""Serve ONE project's deliverables/ folder on 127.0.0.1 so a creator-platform page can fetch large files
(videos are > 10 MB, the browser file_upload tool's limit) and hand them to its <input type=file>.

  serve_files.py <project>/deliverables [port]      -> prints  SERVING http://127.0.0.1:<port>/

Read-only, loopback only, CORS + Private-Network-Access headers so an https page may fetch it.
Stop it (kill the process) as soon as the uploads are done.
"""
import http.server, os, socketserver, sys, functools

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def do_OPTIONS(self):
        self.send_response(204); self.end_headers()
    def list_directory(self, path):          # no directory listings
        self.send_error(404); return None
    def log_message(self, *a): pass

d = os.path.abspath(sys.argv[1]); port = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
socketserver.ThreadingTCPServer.allow_reuse_address = True; socketserver.ThreadingTCPServer.daemon_threads = True
with socketserver.ThreadingTCPServer(("127.0.0.1", port), functools.partial(H, directory=d)) as s:
    print(f"SERVING http://127.0.0.1:{port}/  ({d})", flush=True); s.serve_forever()
