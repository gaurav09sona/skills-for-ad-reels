"""Minimal muse2api client shared by the generation scripts (stdlib only).

Base URL: $MUSE2API_BASE (default http://127.0.0.1:18610)
Key: $MUSE2API_KEY, else MUSE2API_KEY= line in $MUSE2API_ENV
     (default ~/.config/muse2api/.env, with automatic real-user home fallback in sandboxes). Never printed.
"""
import base64, json, mimetypes, os, sys, time, urllib.request, uuid

BASE = os.environ.get("MUSE2API_BASE", "http://127.0.0.1:18610").rstrip("/")


def _default_env():
    cand = os.path.expanduser("~/.config/muse2api/.env")
    if os.path.isfile(cand):
        return cand
    parts = os.path.abspath(__file__).split(os.sep)
    if len(parts) >= 3 and parts[1] in ("Users", "home"):
        alt = os.path.join(os.sep, parts[1], parts[2], ".config", "muse2api", ".env")
        if os.path.isfile(alt):
            return alt
    return cand


_ENV = os.environ.get("MUSE2API_ENV") or _default_env()


def _key():
    k = os.environ.get("MUSE2API_KEY")
    if k:
        return k
    try:
        for line in open(_ENV):
            if line.startswith("MUSE2API_KEY="):
                return line.split("=", 1)[1].strip()
    except OSError:
        pass
    sys.exit("MUSE2API_KEY not set and not found in " + _ENV)


H = {"Authorization": "Bearer " + _key()}


def call(method, path, body=None, timeout=120, retries=5):
    data = json.dumps(body).encode() if body is not None else None
    hdr = {**H, **({"Content-Type": "application/json"} if data else {})}
    r = urllib.request.Request(BASE + path, data=data, method=method, headers=hdr)
    for attempt in range(1, retries + 1):
        try:
            return json.load(urllib.request.urlopen(r, timeout=timeout))
        except Exception:
            if attempt == retries:
                raise
            time.sleep(2)


def multipart(path, fields, files, timeout=600):
    """POST multipart/form-data. files: {field: local_path}."""
    b = uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out += [f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()]
    for k, p in files.items():
        mime = mimetypes.guess_type(p)[0] or "image/png"
        out += [f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{os.path.basename(p)}\"\r\n"
                f"Content-Type: {mime}\r\n\r\n".encode(), open(p, "rb").read(), b"\r\n"]
    out.append(f"--{b}--\r\n".encode())
    r = urllib.request.Request(BASE + path, data=b"".join(out), method="POST",
                               headers={**H, "Content-Type": f"multipart/form-data; boundary={b}"})
    return json.load(urllib.request.urlopen(r, timeout=timeout))


def data_url(path):
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def download(url, out):
    url = url if url.startswith("http") else BASE + url
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=600) as r, open(out, "wb") as f:
        f.write(r.read())


def image_edit(prompt, ref_path, ratio="9:16", poll=8, timeout=900):
    """Image edit via the async task API (sync /v1/images/edits can exceed a reverse proxy's timeout -> 502)."""
    body = {"model": "muse-image", "prompt": prompt, "aspect_ratio": ratio, "reference_image": data_url(ref_path)}
    tid = call("POST", "/v1/images/tasks", body)
    tid = tid.get("id") or tid.get("task_id")
    print(f"  image task {tid}", flush=True)
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(poll)
        t = call("GET", f"/v1/images/tasks/{tid}")
        if t.get("status") == "completed":
            d = t.get("data") or [{}]
            return d[0].get("url") or t.get("url") or (t.get("result") or {}).get("url")
        if t.get("status") == "failed":
            sys.exit("image failed: " + str(t.get("error"))[:200])
    sys.exit("image task timed out")


def video(prompt, first_frame, seconds=10, ratio="9:16", tries=3, poll=15):
    """Image-to-video. Uses JSON reference_image: the multipart path once returned a different character."""
    body = {"model": "muse-video", "duration": seconds, "aspect_ratio": ratio,
            "prompt": prompt, "reference_image": data_url(first_frame)}
    last = None
    for attempt in range(1, tries + 1):
        tid = call("POST", "/v1/videos", body)["id"]
        print(f"  video task {tid} (try {attempt}/{tries})", flush=True)
        while True:
            time.sleep(poll)
            t = call("GET", f"/v1/videos/{tid}")
            if t.get("status") in ("completed", "failed"):
                break
        if t.get("status") == "completed":
            return t["url"]
        last = str(t.get("error"))[:160]
        print("  failed:", last, flush=True)
        if "页面加载超时" in last:
            sys.exit("muse.ai page timeout: restart muse2api on the server, then rerun (finished clips are reused).")
    sys.exit(f"video failed after {tries} tries: {last}")
