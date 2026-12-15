#!/usr/bin/env python3
"""
fetch_news.py — Stage 5c (news). For each beat that references a real/recent event, find the BEST
real article via a GATHER-BROAD → AI-JUDGE → RENDER pipeline, then produce two b-roll options:

  - broll/news_cards/news##.png  — a clean branded HEADLINE CARD from the chosen article (outlet +
    date + headline + thumbnail). Reliable, always fills when an article is chosen.   -> track V9
  - broll/news_shots/news##.png  — a LIVE headless-Chrome screenshot of the article page (walks the
    ranked list until one shoots cleanly; news sites often serve cookie/paywall walls).  -> V10

Why a judge: a raw keyless news search (ddgs.news) returns a MIX — the real Verge/Reuters/CNBC story
sits next to MSN re-syndications, SEO farms, and stock-pump blogs, and result #0 is usually NOT the
best one. So we search several angles, pool + dedupe the candidates, and let Claude pick the article a
sharp editor would actually put on screen for THIS moment — or pick nothing if none are good.

  <whisperx-venv>/bin/python fetch_news.py BROLL_DIR

Reads broll_plan.json beats[].news_queries (list; falls back to legacy news_query string). Needs
ddgs + Pillow + requests + anthropic (whisperx-venv), Chrome, and ANTHROPIC_API_KEY (the judge
degrades to recency-order if the key/SDK is missing, so it never does worse than the old behavior).
"""
import sys, os, json, io, re, time, base64, subprocess, tempfile, shutil, urllib.parse
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
M = 80                                            # safe margin
MODEL = "claude-opus-4-8"
POOL_PER_QUERY = 20                               # results pulled per query/angle
POOL_MAX = 26                                     # cap candidates shown to the judge
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
HEADLINE_FONTS = [os.path.expanduser("~/Library/Fonts/Anton-Regular.ttf"),
                  "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                  "/System/Library/Fonts/Helvetica.ttc"]
BODY_FONTS = ["/System/Library/Fonts/Supplemental/Arial.ttf",
              "/System/Library/Fonts/Helvetica.ttc"]

# re-syndication / aggregator tails to strip from a source name so the card reads clean and so two
# copies of the same story (e.g. "Reuters" and "Reuters on MSN") dedupe to one.
SYND_RE = re.compile(
    r"\s*[·\-–—|]?\s*(?:on|via)\s+"
    r"(msn|yahoo(?:\s+\w+)?|aol|flipboard|google news|microsoft start|smartnews|bing)\b.*$", re.I)


def font(paths, size):
    for p in paths:
        if os.path.isfile(p):
            try: return ImageFont.truetype(p, size)
            except Exception: pass
    return ImageFont.load_default()


def clean_source(s):
    s = SYND_RE.sub("", (s or "").strip())
    return re.sub(r"\.(com|net|org|io|co)$", "", s, flags=re.I) or s


# ---------- gather broad ----------

def news_search(query, n, timelimit=None):
    """One keyless news search (ddgs). timelimit None=any, 'w'=past week, 'm'=past month."""
    from ddgs import DDGS
    kw = {"region": "us-en", "safesearch": "off", "max_results": n}
    if timelimit:
        kw["timelimit"] = timelimit
    for attempt in range(3):
        try:
            res = DDGS().news(query, **kw)
            if res:
                return res
        except TypeError:                         # this ddgs build rejects timelimit -> drop it
            kw.pop("timelimit", None)
        except Exception as e:
            print(f"      ddgs.news retry {attempt+1}: {e}")
        time.sleep(2 * (attempt + 1))
    return []


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", "", (t or "").lower())[:60]


def gather(queries):
    """Search every angle (+ a past-month recency pass), dedupe by url AND normalized headline,
    return a pool sorted most-recent-first."""
    pool, seen = [], set()
    for q in queries:
        for tl in (None, "m"):
            for art in news_search(q, POOL_PER_QUERY, timelimit=tl):
                key = (art.get("url") or "").split("?")[0].rstrip("/") or norm_title(art.get("title"))
                tkey = norm_title(art.get("title"))
                if not key or key in seen or (tkey and tkey in seen):
                    continue
                seen.add(key)
                if tkey:
                    seen.add(tkey)
                pool.append(art)
    pool.sort(key=lambda a: (a.get("date") or ""), reverse=True)    # recent first
    return pool[:POOL_MAX]


# ---------- AI judge ----------

JUDGE_SYS = """You pick the single best REAL news article to put on screen as b-roll at a specific
moment in a fast-paced first-person tech/AI Instagram Reel. You're given what the creator is SAYING
at that exact moment and a numbered list of candidate articles from a live news search (headline,
outlet, date, snippet). Choose the article a sharp video editor would cut to in order to back up that
moment. Rank candidates best-first by:
- RELEVANCE (most important): the article must be about the SAME real event / launch / ban /
  controversy / milestone the creator is referencing. Reject anything off-topic, generic, or only
  keyword-matching the words.
- CREDIBILITY: strongly prefer recognizable mainstream tech/business/news outlets (The Verge,
  TechCrunch, Reuters, Bloomberg, CNBC, Ars Technica, Wired, The Information, NYT, WSJ, FT, Axios,
  The Guardian, AP, Engadget). Demote and usually drop: MSN/Yahoo re-syndications, SEO/content farms,
  press-release wires, stock-pump blogs (Motley Fool, Seeking Alpha, Zacks), listicles, and unknown
  blogs.
- RECENCY: prefer the most recent article about the actual event.
- ON-SCREEN PUNCH: prefer a clear, declarative headline; all else equal prefer one that has an image.

Return `ranked`: the candidate indices best-first (you may include 2-5 good ones as fallbacks for the
screenshot). If NONE of the candidates are a genuinely relevant, credible match, return an EMPTY
`ranked` list — it is far better to show nothing than to put a bad or irrelevant article on screen.
Do not force a pick."""

JUDGE_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "ranked": {"type": "array", "items": {"type": "integer"},
                   "description": "candidate indices, best first; EMPTY if none are good"},
        "reason": {"type": "string", "description": "one short line on the top pick or why none fit"},
    }, "required": ["ranked", "reason"],
}


def judge(client, beat_text, prev_text, next_text, pool, full_transcript=""):
    """Return candidate indices ranked best-first (or [] if none good). Degrades to recency-order
    (the pool is already recency-sorted) if there is no client or the call fails."""
    if not client:
        return list(range(len(pool)))
    lines = []
    for k, a in enumerate(pool):
        src = clean_source(a.get("source") or "?")
        date = (a.get("date") or "")[:10]
        title = (a.get("title") or "").strip()[:140]
        body = (a.get("body") or "").strip()[:160]
        img = " [has image]" if a.get("image") else ""
        lines.append(f"[{k}] {src} ({date}){img} — {title}\n      {body}")
    ctx = f'FULL REEL TRANSCRIPT (broader context):\n"{full_transcript}"\n\n' if full_transcript else ""
    user = (f"{ctx}"
            f'AT THIS MOMENT the creator is saying: "{beat_text}"\n'
            f'(just before: "{prev_text}"  ·  just after: "{next_text}")\n\n'
            f"Candidate articles from a live news search:\n" + "\n".join(lines) +
            "\n\nReturn `ranked` = candidate indices best-first for backing THIS moment, or an empty "
            "list if none are a genuinely relevant + credible match.")
    try:
        msg = client.messages.create(
            model=MODEL, max_tokens=2000, thinking={"type": "adaptive"}, system=JUDGE_SYS,
            output_config={"format": {"type": "json_schema", "schema": JUDGE_SCHEMA}},
            messages=[{"role": "user", "content": user}])
        if msg.stop_reason == "refusal":
            return list(range(len(pool)))
        out = json.loads("".join(b.text for b in msg.content if b.type == "text"))
        ranked = [i for i in out.get("ranked", []) if isinstance(i, int) and 0 <= i < len(pool)]
        return ranked, out.get("reason", "")
    except Exception as e:
        print(f"      judge failed ({e}) — falling back to recency order")
        return list(range(len(pool))), "fallback: recency order"


# ---------- render ----------

def fetch_image(url):
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=12)
        if r.status_code == 200 and "image" in r.headers.get("content-type", ""):
            im = Image.open(io.BytesIO(r.content)); im.load()
            return im.convert("RGB")
    except Exception:
        pass
    return None


def cover(im, bw, bh):
    """Scale-crop an image to exactly bw x bh (cover)."""
    iw, ih = im.size
    s = max(bw / iw, bh / ih)
    im = im.resize((max(1, int(iw * s)), max(1, int(ih * s))), Image.LANCZOS)
    x = (im.size[0] - bw) // 2; y = (im.size[1] - bh) // 2
    return im.crop((x, y, x + bw, y + bh))


def wrap(draw, text, fnt, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            out.append(cur); cur = w
    if cur:
        out.append(cur)
    return out


def render_card(art, dst):
    """Render a 1080x1920 news headline card from a ddgs.news result dict."""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):                            # vertical gradient bg
        t = y / H
        d.line([(0, y), (W, y)],
               fill=(int(0x10 + (0x1b - 0x10) * t), int(0x13 + (0x25 - 0x13) * t),
                     int(0x1f + (0x40 - 0x1f) * t)))

    outlet = clean_source(art.get("source") or "NEWS").upper()[:24]
    draw_raw = (art.get("date") or "")
    date = draw_raw[:10] if re.match(r"\d{4}-\d{2}-\d{2}", draw_raw) else ""   # ignore garbled dates
    headline = art.get("title") or art.get("body") or "Breaking news"

    y = 300
    # BREAKING pill
    pill = font(HEADLINE_FONTS, 40); label = "BREAKING"
    pw = d.textlength(label, font=pill)
    d.rounded_rectangle([M, y, M + pw + 110, y + 78], radius=39, fill=(214, 40, 40))
    d.ellipse([M + 34, y + 31, M + 50, y + 47], fill=(255, 255, 255))
    d.text((M + 66, y + 16), label, font=pill, fill=(255, 255, 255))
    d.text((M + pw + 140, y + 18), outlet, font=font(BODY_FONTS, 40), fill=(150, 170, 210))
    y += 150

    # thumbnail (cover-crop into a 16:9-ish band)
    thumb = fetch_image(art.get("image")) if art.get("image") else None
    if thumb:
        bw, bh = W - 2 * M, 560
        img.paste(cover(thumb, bw, bh), (M, y))
        d.rectangle([M, y, M + bw, y + bh], outline=(60, 80, 120), width=3)
        y += bh + 70

    # headline
    hf = font(HEADLINE_FONTS, 104)
    lines = wrap(d, headline, hf, W - 2 * M)[:6]
    for ln in lines:
        d.text((M, y), ln, font=hf, fill=(255, 255, 255)); y += 118

    # footer
    foot = font(BODY_FONTS, 40)
    src = art.get("url", "").split("/")[2] if "://" in art.get("url", "") else outlet.lower()
    footer = f"{src}   ·   {date}" if date else src
    d.text((M, H - 150), footer, font=foot, fill=(150, 170, 210))
    img.save(dst, "PNG")


# ---------- live page screenshot (the hard part) ----------
# Our LOCAL headless Chrome gets walled by most news sites (cookie/consent/paywall/bot checks), which
# is why V10 used to be near-empty. The fix: render through CLEAN-IP services that run real browsers
# server-side (so the site sees a normal visitor, not our flagged headless), try several, and VALIDATE
# each result so a blank/consent-wall image is rejected instead of placed. Then we walk the judge's
# ranked list, so if the top article is an un-screenshottable holdout, the next vetted one fills V10.
from PIL import ImageStat

def is_content(content, min_dim=600, min_bytes=22000, min_var=22.0):
    """Reject blanks, spinners, and cookie/consent walls: a real article page has high pixel variance;
    a wall/placeholder is mostly one flat color (low variance)."""
    try:
        im = Image.open(io.BytesIO(content)).convert("RGB")
    except Exception:
        return False
    if min(im.size) < min_dim or len(content) < min_bytes:
        return False
    return (sum(ImageStat.Stat(im).stddev) / 3.0) >= min_var


def _get(url, **kw):
    kw.setdefault("timeout", 50); kw.setdefault("headers", {"User-Agent": UA})
    return requests.get(url, **kw)


def svc_microlink(url):                            # best quality (2x DPR), ~50/day free
    r = _get("https://api.microlink.io/", params={
        "url": url, "screenshot": "true", "meta": "false",
        "viewport.width": 1080, "viewport.height": 1920, "screenshot.type": "png"}, timeout=70)
    shot = (r.json().get("data") or {}).get("screenshot", {}).get("url")
    return _get(shot, timeout=50).content if shot else None


def svc_thumio(url):                               # keyless, 1000/mo
    r = _get(f"https://image.thum.io/get/viewportWidth/1080/width/1080/crop/1920/"
             f"noanimate/wait/5/{url}", timeout=55)
    return r.content if r.status_code == 200 else None


def svc_mshots(url):                               # keyless (WordPress); returns a spinner until ready
    api = "https://s.wordpress.com/mshots/v1/" + urllib.parse.quote(url, safe="") + "?w=1080&h=1920"
    for _ in range(5):
        c = _get(api, timeout=30).content
        if is_content(c):
            return c
        time.sleep(4)
    return None


def svc_local(url):                                # last resort: our own headless (often walled)
    prof = tempfile.mkdtemp(prefix="hf_news_"); dst = os.path.join(prof, "s.png")
    try:
        subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
             "--no-default-browser-check", f"--user-data-dir={prof}", f"--user-agent={UA}",
             "--lang=en-US", "--window-size=1080,1920", "--force-device-scale-factor=1",
             "--virtual-time-budget=8000", f"--screenshot={dst}", url],
            timeout=50, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return open(dst, "rb").read() if os.path.isfile(dst) else None
    except Exception:
        return None
    finally:
        shutil.rmtree(prof, ignore_errors=True)


SHOOTERS = [("microlink", svc_microlink), ("mshots", svc_mshots),
            ("thum.io", svc_thumio), ("local", svc_local)]


# ---------- VISION QA GATE (the part that actually matters for a Reel) ----------
# is_content() only rejects BLANK images — it happily passes error pages, cookie/consent walls, ad
# gaps, "upgrade your browser" nags, and tiny zoomed-out full-page dumps, all of which look terrible
# as full-screen b-roll. So every candidate shot is shown to Claude VISION, which judges how it LOOKS
# and rejects anything that isn't a clean, legible article view. A beat with no good-looking shot is
# left EMPTY — an error page on screen is worse than nothing.
QA_SYS = """You are a strict visual QA gate for B-ROLL in a vertical Instagram Reel. You are shown a
screenshot captured from a news-article URL. It will appear FULL-SCREEN behind a talking head, so it
must look clean and legible on a phone.

ACCEPT (ok=true) ONLY a clean capture of the actual article: a clearly readable headline and/or a
real editorial hero image, looking like genuine, premium news content.

REJECT (ok=false) if ANY of these are true:
- an error page (404, "connection timed out", Cloudflare, 5xx, "site can't be reached");
- a cookie / consent / GDPR banner, or a paywall / login / "subscribe" wall covering content;
- an "upgrade your browser", app-install, newsletter, or notification nag/overlay;
- a visible ADVERTISEMENT or promotional banner (a product/sale graphic), OR heavy site
  navigation/header/menu chrome, taking up a noticeable part of the frame (especially the top);
- a big empty AD GAP / grey placeholder band, or mostly blank/white space;
- text so small / zoomed-out (a full-page dump) that it's illegible on a phone;
- it's a homepage, search-results, or section page rather than the article itself.

A premium result is JUST the article: a big readable headline + a clean editorial photo/illustration,
little-to-no nav bar, NO ads. score = 0-100 on that bar (legibility, framing, appeal, freedom from
ads/chrome); a shot with a prominent ad banner or grey ad-gap should score under 55. issue = a few
words naming the main problem (or "clean"). Be harsh: when unsure, reject — an empty slot beats an
ad-cluttered or broken page on screen."""

QA_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "ok": {"type": "boolean"},
        "score": {"type": "integer", "description": "0-100 visual quality as phone b-roll"},
        "issue": {"type": "string", "description": "short reason / main problem, or 'clean'"},
    }, "required": ["ok", "score", "issue"],
}
QA_PASS = 68                                        # min score to accept


def grade_shot(client, path, beat_text):
    """Vision verdict on a screenshot. No client -> accept (degrade to is_content-only). Transient
    error -> reject this attempt (keep trying other renderers/articles)."""
    if not client:
        return {"ok": True, "score": 75, "issue": "no-vision-client"}
    try:
        data = base64.standard_b64encode(open(path, "rb").read()).decode()
        msg = client.messages.create(
            model=MODEL, max_tokens=700, thinking={"type": "adaptive"}, system=QA_SYS,
            output_config={"format": {"type": "json_schema", "schema": QA_SCHEMA}},
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                             "data": data}},
                {"type": "text", "text": f'This will be full-screen b-roll behind a talking head in a '
                 f'vertical Instagram Reel, at a moment where the creator says: "{beat_text}". '
                 f'Grade how it LOOKS.'}]}])
        if msg.stop_reason == "refusal":
            return {"ok": False, "score": 0, "issue": "refusal"}
        return json.loads("".join(b.text for b in msg.content if b.type == "text"))
    except Exception as e:
        return {"ok": False, "score": 0, "issue": f"qa-error:{type(e).__name__}"}


def capture_best(client, beat_text, cand, dst, max_qa=8):
    """Walk ranked articles x renderers; keep the FIRST capture that passes the vision QA gate. Returns
    (method, article, grade) or None. Never keeps a visually-bad shot."""
    tmp = dst + ".tmp.png"; qa = 0
    try:
        for art in cand:
            url = art.get("url")
            if not url:
                continue
            for name, fn in SHOOTERS:
                try:
                    content = fn(url)
                except Exception:
                    content = None
                if not content or not is_content(content):
                    continue
                with open(tmp, "wb") as f:
                    f.write(content)
                g = grade_shot(client, tmp, beat_text); qa += 1
                if g.get("ok") and g.get("score", 0) >= QA_PASS:
                    os.replace(tmp, dst)
                    return name, art, g
                if qa >= max_qa:
                    return None
        return None
    finally:
        if os.path.exists(tmp):
            try: os.remove(tmp)
            except Exception: pass


def main():
    broll_dir = sys.argv[1]
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))["beats"]
    # clear stale cards/shots so a beat the judge now rejects can't keep a leftover file
    cards = os.path.join(broll_dir, "news_cards"); shutil.rmtree(cards, ignore_errors=True)
    shots = os.path.join(broll_dir, "news_shots"); shutil.rmtree(shots, ignore_errors=True)
    os.makedirs(cards, exist_ok=True); os.makedirs(shots, exist_ok=True)

    try:
        import anthropic
        client = anthropic.Anthropic() if os.environ.get("ANTHROPIC_API_KEY") else None
    except Exception:
        client = None
    if not client:
        print("  (no ANTHROPIC_API_KEY/anthropic — judge disabled, using recency order)")

    by_i = {b["i"]: b for b in plan}
    full_transcript = " ".join(b.get("text", "") for b in plan).strip()   # whole reel, for judge context

    def queries_for(b):
        qs = b.get("news_queries")
        if isinstance(qs, list) and qs:
            return [q for q in qs if q]
        return [b["news_query"]] if b.get("news_query") else []

    KEEP = ("url", "source", "title", "date", "image", "body")

    def do_beat(b):
        i = b["i"]
        pool = gather(queries_for(b))
        if not pool:
            return (i, False, False, "no candidates", [])
        prev_t = (by_i.get(i - 1) or {}).get("text", "")
        next_t = (by_i.get(i + 1) or {}).get("text", "")
        res = judge(client, b.get("text", ""), prev_t, next_t, pool, full_transcript)
        ranked, reason = res if isinstance(res, tuple) else (res, "")
        if not ranked:
            return (i, False, False, f"judge: none of {len(pool)} fit — {reason}", [])
        cand = [pool[idx] for idx in ranked[:6]]          # ranked shortlist (best first)
        best = cand[0]
        card_ok = False
        try:
            render_card(best, os.path.join(cards, f"news{i:02d}.png")); card_ok = True
        except Exception as e:
            print(f"      [{i:02d}] card render failed: {e}")
        # vision-QA-gated screenshot: walk articles x renderers until one LOOKS good
        res = capture_best(client, b.get("text", ""), cand, os.path.join(shots, f"news{i:02d}.png"))
        if res:
            mname, mart, g = res
            shot_info = f"  [shot {clean_source(mart.get('source') or '?')} via {mname} q{g.get('score')}]"
        else:
            shot_info = "  [no good-looking shot]"
        trimmed = [{k: a.get(k) for k in KEEP} for a in cand]
        info = (f"{len(pool)} cand -> {clean_source(best.get('source') or '?')}: "
                f"{(best.get('title') or '')[:46]}" + shot_info)
        return (i, card_ok, bool(res), info, trimmed)

    jobs = [b for b in plan if queries_for(b)]
    nc = ns = 0; chosen = {}
    with ThreadPoolExecutor(max_workers=5) as ex:          # parallel (search+judge+shot per beat)
        for f in as_completed({ex.submit(do_beat, b): b for b in jobs}):
            i, c, s, info, trimmed = f.result()
            nc += int(c); ns += int(s)
            if trimmed:
                chosen[str(i)] = trimmed
            print(f"  [{i:02d}] card={'Y' if c else 'n'} shot={'Y' if s else 'n'}  {info}")
    # persist the ranked picks so screenshots can be re-tried cheaply (reshoot_news.py) without re-judging
    json.dump(chosen, open(os.path.join(broll_dir, "news_chosen.json"), "w"), indent=2)
    print(f"news: {nc} cards, {ns} live shots over {len(jobs)} beats -> {cards} / {shots}")


if __name__ == "__main__":
    main()
