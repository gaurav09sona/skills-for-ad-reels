#!/usr/bin/env python3
"""
Render every proposed retake cut as one reviewable HTML page.

    ./build_cuts_review.py <out.html> <clip_cuts.json> [...]

Each card shows what gets deleted, what survives in its place, and the
timestamp to scrub to in Premiere if you want to hear it.
"""
import html
import json
import os
import sys


def ts(seconds):
    m, s = divmod(seconds, 60)
    return f"{int(m):02d}:{s:05.2f}"


CSS = """
:root{--bg:#faf9f7;--card:#fff;--ink:#1a1a1a;--muted:#6b6b6b;--line:#e3e0dc;
--del:#b3261e;--del-bg:#fdf0ef;--keep:#1c6b3c;--keep-bg:#eef7f1;--accent:#2d4a7c;}
:root:not([data-theme="light"]){}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
--bg:#16161a;--card:#1e1e24;--ink:#eceaea;--muted:#9a9a9a;--line:#33333c;
--del:#ff8a80;--del-bg:#2a1a1a;--keep:#7ee0a6;--keep-bg:#14251c;--accent:#9db8e8;}}
:root[data-theme="dark"]{--bg:#16161a;--card:#1e1e24;--ink:#eceaea;--muted:#9a9a9a;
--line:#33333c;--del:#ff8a80;--del-bg:#2a1a1a;--keep:#7ee0a6;--keep-bg:#14251c;--accent:#9db8e8;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;padding:32px 20px 80px}
.wrap{max-width:920px;margin:0 auto}
h1{font-size:26px;margin:0 0 6px}
.sub{color:var(--muted);margin:0 0 28px}
h2{font-size:19px;margin:38px 0 4px;padding-top:20px;border-top:1px solid var(--line)}
.clipmeta{color:var(--muted);font-size:14px;margin:0 0 16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;
padding:16px 18px;margin:0 0 14px}
.time{font:600 13px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--accent);
letter-spacing:.02em;margin-bottom:10px}
.lbl{font-size:11px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;
margin-bottom:4px}
.block{border-radius:7px;padding:9px 12px;margin-bottom:10px}
.del{background:var(--del-bg)}.del .lbl{color:var(--del)}
.keep{background:var(--keep-bg)}.keep .lbl{color:var(--keep)}
.keep:last-child,.del:last-child{margin-bottom:0}
.why{color:var(--muted);font-size:14px;font-style:italic;margin-top:10px}
.tot{background:var(--card);border:1px solid var(--line);border-radius:10px;
padding:14px 18px;margin-bottom:24px}
table{width:100%;border-collapse:collapse;font-size:15px}
td{padding:5px 0}td:last-child{text-align:right;font-variant-numeric:tabular-nums}
.none{color:var(--muted);font-style:italic}
"""


def main():
    out = sys.argv[1]
    srcs = sys.argv[2:]
    if not srcs:
        sys.exit("no cuts files given")

    clips, grand, ncuts = [], 0.0, 0
    for path in sorted(srcs):
        name = os.path.basename(path).replace("_cuts.json", "")
        cuts = json.load(open(path))
        removed = sum(c["end"] - c["start"] for c in cuts)
        grand += removed
        ncuts += len(cuts)
        clips.append((name, cuts, removed))

    p = [f"<title>Retake cuts to review</title><style>{CSS}</style>",
         "<div class=wrap>",
         "<h1>Retake cuts to review</h1>",
         "<p class=sub>Every place the line was restarted. The last attempt is kept, "
         "everything before it goes. Scrub to the timestamp in the original clip to hear "
         "any you are unsure about.</p>",
         "<div class=tot><table>"]
    for name, cuts, removed in clips:
        p.append(f"<tr><td>{html.escape(name)}</td><td>{len(cuts)} cuts, "
                 f"{removed/60:.1f} min removed</td></tr>")
    p.append(f"<tr><td><b>Total</b></td><td><b>{ncuts} cuts, "
             f"{grand/60:.1f} min removed</b></td></tr></table></div>")

    for name, cuts, removed in clips:
        p.append(f"<h2>{html.escape(name)}</h2>")
        p.append(f"<p class=clipmeta>{len(cuts)} cuts &middot; "
                 f"{removed/60:.1f} min removed</p>")
        if not cuts:
            p.append("<p class=none>No retakes detected in this clip.</p>")
        for c in cuts:
            p.append("<div class=card>")
            p.append(f"<div class=time>{ts(c['start'])} &rarr; {ts(c['end'])}"
                     f" &nbsp;&middot;&nbsp; {c['end']-c['start']:.1f}s</div>")
            p.append("<div class='block del'><div class=lbl>Deleted</div>"
                     f"{html.escape(c['text'])}</div>")
            if c.get("kept"):
                p.append("<div class='block keep'><div class=lbl>Kept instead</div>"
                         f"{html.escape(c['kept'])}</div>")
            if c.get("reason"):
                p.append(f"<div class=why>{html.escape(c['reason'])}</div>")
            p.append("</div>")

    p.append("</div>")
    with open(out, "w") as fh:
        fh.write("\n".join(p))
    print(f"{out}: {len(clips)} clips, {ncuts} cuts, {grand/60:.1f} min removed")


if __name__ == "__main__":
    main()
