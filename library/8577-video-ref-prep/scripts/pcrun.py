#!/usr/bin/env python3
"""Run PhotoCraft MCP tool calls in ONE session, live app or headless.

  pcrun.py [--headless ROOT] [--png FILE] TOOL [JSON_ARGS] [TOOL [JSON_ARGS] ...]
  pcrun.py --steps steps.json [--headless ROOT]     # [[tool, {args}], ...]

Bridge mode (default) drives the running app (`photocraft-agent`, port 7878); state lives in
the app, so separate invocations see the same documents.

--headless ROOT starts a windowless engine whose read/write root is ROOT. State lives only for
this one invocation, so open, edit and save in the same call (save a .pcraft to carry layers
over to the next call). Use it when the live app isn't wanted or several agents work at once.

Image results (render_preview, ui_screenshot) go to --png FILE, or ./pc-<tool>-<n>.png.
Exit code 1 if any call errored. Never prints the control token.
"""
import base64, json, os, shutil, subprocess, sys

PORT = os.environ.get("PHOTOCRAFT_PORT", "7878")
TOKEN = os.environ.get("PHOTOCRAFT_TOKEN_FILE",
                       os.path.expanduser("~/.config/photocraft/control.token"))
SHARED_CLI = "/home/sharedmacmini/apps/bin/photocraft-cli"  # shared install for every user on this machine
CLI = os.environ.get("PHOTOCRAFT_CLI") \
    or (SHARED_CLI if os.path.exists(SHARED_CLI) else None) \
    or shutil.which("photocraft-cli") \
    or os.path.expanduser("~/.local/bin/photocraft-cli")


def parse(argv):
    opts = {"headless": None, "png": None, "steps": None}
    calls, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a in ("--headless", "--png", "--steps"):
            opts[a[2:]] = argv[i + 1]
            i += 2
            continue
        args = {}
        if i + 1 < len(argv) and argv[i + 1].lstrip().startswith("{"):
            args = json.loads(argv[i + 1])
            i += 1
        calls.append((a, args))
        i += 1
    if opts["steps"]:
        with open(opts["steps"]) as f:
            calls += [(s[0], s[1] if len(s) > 1 else {}) for s in json.load(f)]
    return opts, calls


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        sys.exit(__doc__)
    opts, calls = parse(argv)
    if not calls:
        sys.exit(__doc__)
    if opts["headless"]:
        root = os.path.abspath(os.path.expanduser(opts["headless"]))
        cmd = [CLI, "mcp", "--automation-read-root", root, "--automation-write-root", root]
    else:
        cmd = [CLI, "mcp", "--bridge", f"127.0.0.1:{PORT}", "--control-token-file", TOKEN]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    seq = 0

    def rpc(method, params, notify=False):
        nonlocal seq
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            seq += 1
            msg["id"] = seq
        p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()
        while not notify:
            line = p.stdout.readline()
            if not line:
                sys.exit("photocraft-cli exited" + ("" if opts["headless"] else
                         "; is the app running? try: photocraft-agent"))
            r = json.loads(line)
            if r.get("id") == seq:
                return r

    rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "pcrun.py", "version": "1"}})
    rpc("notifications/initialized", {}, notify=True)

    failed, imgs = False, 0
    for n, (name, args) in enumerate(calls):
        r = rpc("tools/call", {"name": name, "arguments": args})
        if "error" in r:
            print(f"[{n}:{name}] JSON-RPC error: {r['error']}")
            failed = True
            continue
        res = r["result"]
        failed |= bool(res.get("isError"))
        for c in res.get("content", []):
            if c.get("type") == "image":
                out = opts["png"] if opts["png"] and imgs == 0 else f"pc-{name}-{n}.png"
                imgs += 1
                with open(out, "wb") as f:
                    f.write(base64.b64decode(c["data"]))
                print(f"[{n}:{name}] image -> {out}")
            else:
                print(f"[{n}:{name}]{' ERROR' if res.get('isError') else ''} {c.get('text', c)}")
    p.stdin.close()
    p.wait(timeout=30)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
