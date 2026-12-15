#!/usr/bin/env python3
"""
reshoot_news.py — re-attempt ONLY the live page screenshots (V10) using the ranked picks that
fetch_news.py already chose + persisted to news_chosen.json. Lets you iterate on screenshot success
(services are flaky / rate-limited / wall-dependent) WITHOUT paying for another search+judge pass.

  <whisperx-venv>/bin/python reshoot_news.py BROLL_DIR

For each beat it walks the ranked article shortlist through the multi-service shooter chain
(microlink -> mShots -> thum.io -> local headless) behind the SAME vision-QA gate as fetch_news, and
keeps the first shot that LOOKS good (clean, legible article — no error page / wall / ad-gap / tiny
zoomed-out dump). RESHOOT_ALL=1 redoes every beat (default: only fill missing ones). Needs the beat
text from broll_plan.json (for the QA prompt) + ANTHROPIC_API_KEY for the vision gate.
"""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor, as_completed
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)
import fetch_news as fn                                 # capture_best / is_content / clean_source


def main():
    broll_dir = sys.argv[1]
    chosen = json.load(open(os.path.join(broll_dir, "news_chosen.json")))
    text_by_i = {b["i"]: b.get("text", "")
                 for b in json.load(open(os.path.join(broll_dir, "broll_plan.json")))["beats"]}
    shots = os.path.join(broll_dir, "news_shots"); os.makedirs(shots, exist_ok=True)
    redo_all = bool(os.environ.get("RESHOOT_ALL"))
    try:
        import anthropic
        client = anthropic.Anthropic() if os.environ.get("ANTHROPIC_API_KEY") else None
    except Exception:
        client = None
    if not client:
        print("  (no ANTHROPIC_API_KEY — vision QA disabled, accepting any non-blank page)")

    def do(item):
        i, cand = item
        dst = os.path.join(shots, f"news{int(i):02d}.png")
        bt = text_by_i.get(int(i), "")
        if not redo_all and os.path.isfile(dst):           # keep only if the EXISTING shot passes QA
            g = fn.grade_shot(client, dst, bt)
            if g.get("ok") and g.get("score", 0) >= fn.QA_PASS:
                return (i, "kept", f"q{g.get('score')}")
        res = fn.capture_best(client, bt, cand, dst)
        if res:
            name, art, g = res
            return (i, "shot", f"{fn.clean_source(art.get('source') or '?')} via {name} q{g.get('score')}")
        if os.path.exists(dst):                           # drop a now-rejected stale shot
            try: os.remove(dst)
            except Exception: pass
        return (i, "miss", None)

    items = sorted(chosen.items(), key=lambda kv: int(kv[0]))
    got = kept = miss = 0
    with ThreadPoolExecutor(max_workers=5) as ex:
        for f in as_completed({ex.submit(do, it): it for it in items}):
            i, status, info = f.result()
            got += status == "shot"; kept += status == "kept"; miss += status == "miss"
            print(f"  [{int(i):02d}] {status}" + (f"  {info}" if info else ""))
    print(f"reshoot: {got} new, {kept} already-good, {miss} still-missing -> {shots}")


if __name__ == "__main__":
    main()
