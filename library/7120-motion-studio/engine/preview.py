"""Open the scene in the system's default browser for a person to watch.

Run from the project's build/ folder with plain `python`:

  python preview.py [--fmt F] [--t 3.2] [--debug] [--query KEY=VALUE] [--no-open] [--port 8765]

Serves build/ on http://127.0.0.1:8765 (or a free port when that one is taken) and
opens scene.html with the preview player: Space plays and pauses, the arrow keys
step one frame, the scrubber seeks, and the bar switches formats and the debug
overlay. Open it in your own browser. Stop with Ctrl+C.
"""
from __future__ import annotations

import argparse
import socket
import sys
import time
import urllib.parse
import webbrowser

from common import die, load_timeline, resolve_formats
from render import parse_query
from server import StaticServer

DEFAULT_PORT = 8765


def port_busy(port: int) -> bool:
    # A connect test, because Windows lets a second server bind a port that is already in use.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.25)
        return s.connect_ex(("127.0.0.1", port)) == 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="preview.py", description="Serve the scene and open it in the system browser.")
    ap.add_argument("--fmt", default=None, help="format (default: primary format)")
    ap.add_argument("--t", type=float, default=None, help="start paused at this time")
    ap.add_argument("--debug", action="store_true", help="safe-zone, timing and beat overlay")
    ap.add_argument("--query", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--no-open", action="store_true", help="only serve and print the URL")
    a = ap.parse_args(argv)
    try:
        tl = load_timeline()
    except (OSError, ValueError) as e:
        die(str(e))
    fmt = resolve_formats(a.fmt or tl["primary_format"], tl)[0]
    params = [("fmt", fmt)]
    if tl.get("alpha"):
        params.append(("alpha", "1"))
    if a.t is not None:
        params.append(("t", f"{a.t:g}"))
    if a.debug:
        params.append(("debug", "1"))
    params += parse_query(a.query)
    port = a.port if a.port and not port_busy(a.port) else 0
    try:
        srv = StaticServer(port=port)
    except OSError:
        srv = StaticServer(port=0)
    with srv:
        url = f"{srv.url}/scene.html?{urllib.parse.urlencode(params)}"
        print(f"preview: {url}", flush=True)
        if not a.no_open:
            webbrowser.open(url)
        print("serving build/ until Ctrl+C", flush=True)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("preview stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
