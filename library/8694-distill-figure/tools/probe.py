#!/usr/bin/env python3
"""probe.py — verify a figure is actually INTERACTIVE (not just a pretty static image).

The screenshot loop (render.py) shows how a figure *looks*; it does NOT prove that
hovering/clicking does anything. This drives real pointer events on real marks and
reports whether the DOM reacts — the check that catches "looks right, does nothing."

What it does, headless:
  • d3/SVG marks (.node, rect.cell, .pill, [data-hover-demo], [data-probe]):
      hover one → did any DOM attribute/state change (linked highlight / tooltip)?
      click one → did the DOM change (selection / readout)?
  • Vega marks (.mark-symbol path, .mark-rect path):
      hover → tooltip shown?  click → page changes?  brush → DOM changes?
  • every <input>/<select>: flip to a DIFFERENT value → did the page change?
  • [role=tab] buttons: click a non-active tab → did the panel change?
  • fails loudly if NO interactive surface is found at all.

Usage:
  python3 probe.py path/to/figure.html [--root .]

Exit status is informational; READ the printed report and fix anything marked ✗.
"""
import argparse, http.server, socketserver, socket, threading, sys
from pathlib import Path
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright not found; use the python that has it (see render.py header).")

# d3-side marks our lib emits (plus generic opt-in hooks for hand-rolled figures)
D3_MARKS = ".node, rect.cell, .pill, [data-hover-demo], [data-probe]"


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("figure"); ap.add_argument("--root", default=None)
    ap.add_argument("--wait", type=int, default=1500)
    a = ap.parse_args()
    fig = Path(a.figure).resolve(); root = Path(a.root).resolve() if a.root else fig.parent
    try:
        rel = fig.relative_to(root)
    except ValueError:
        sys.exit(f"figure {fig} is not inside root {root}; pass --root")
    port = free_port()
    handler = lambda *x, **k: http.server.SimpleHTTPRequestHandler(*x, directory=str(root), **k)
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    httpd.log_message = lambda *x, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/{rel.as_posix()}"

    def ok(b): return "✓" if b else "✗"
    report = []
    found_surface = False
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome", headless=True)
        pg = br.new_page(viewport={"width": 1100, "height": 820}, device_scale_factor=1)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(a.wait)

        body_html = lambda: pg.locator("body").inner_html()

        def park():
            # neutral baseline: mouse in the corner, off any mark
            pg.mouse.move(2, 2); pg.wait_for_timeout(300)

        # ---------- d3 / SVG marks (probed per mark type) ----------
        groups = [(".node", "nodes"), ("rect.cell", "cells"), (".pill", "pills"),
                  ("[data-probe]", "data-probe marks")]
        present = [(s, name) for s, name in groups if pg.locator(s).count()]
        if not present and pg.locator("[data-hover-demo]").count():
            present = [("[data-hover-demo]", "hover-demo mark")]
        if present:
            found_surface = True
            counts = ", ".join(f"{pg.locator(s).count()} {name}" for s, name in present)
            report.append(f"  d3/SVG marks found: {counts}")
            click_hits = []
            for s, name in present:
                loc = pg.locator(s); m = loc.nth(loc.count() // 2)
                try:
                    bb = m.bounding_box()
                    if not bb:
                        report.append(f"  ✗ probe a d3 mark ({name}) → no bounding box (hidden?)")
                        continue
                    # raw mouse events at coordinates, NOT locator.hover()/click():
                    # marks overlap all the time (clusters, hit-rects under dots) and
                    # actionability retries would stall; a real user's pointer doesn't care.
                    # For large surfaces probe off-center — the center is where marks pile up.
                    fx, fy = (0.3, 0.25) if bb["width"] * bb["height"] > 20000 else (0.5, 0.5)
                    cx, cy = bb["x"] + bb["width"] * fx, bb["y"] + bb["height"] * fy
                    park(); base = body_html()
                    pg.mouse.move(cx, cy); pg.wait_for_timeout(350)
                    hovered = body_html() != base
                    # every linked view must react to hover — that IS the figure
                    report.append(f"  {ok(hovered)} hover a d3 mark ({name}) → DOM reacts (linked highlight / tooltip)")
                    park(); base = body_html()
                    pg.mouse.click(cx, cy); pg.wait_for_timeout(350); park()
                    if body_html() != base: click_hits.append(name)
                except Exception as e:
                    report.append(f"  ✗ probe a d3 mark ({name}) → failed: {e}")
            # click is optional per mark type; flag only if NOTHING anywhere is clickable
            if click_hits:
                report.append(f"  ✓ click a d3 mark → DOM changes ({', '.join(click_hits)})")
            else:
                report.append("  – click: no d3 mark reacts to click (fine if the figure is "
                              "hover/controls-driven; wire onClick/toggleSelect if clicking is intended)")

        # ---------- Vega marks ----------
        marks = pg.locator(".mark-symbol path, .mark-rect path")
        n = marks.count()
        if n:
            found_surface = True
            report.append(f"  Vega marks found: {n}")
            m = marks.nth(n // 2); bb = m.bounding_box()
            cx, cy = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
            park(); body0 = pg.locator("body").inner_text()
            pg.mouse.move(cx, cy); pg.wait_for_timeout(400)
            tip = pg.locator("#vg-tooltip-element")
            tvis = tip.count() > 0 and tip.is_visible()
            report.append(f"  {ok(tvis)} hover a Vega mark → tooltip appears")
            pg.mouse.click(cx, cy); pg.wait_for_timeout(400)
            report.append(f"  {ok(pg.locator('body').inner_text() != body0)} click a Vega mark → page text changes")
            # brush
            svg = pg.locator(".mark-symbol, .mark-rect").first
            sb = svg.bounding_box(); park(); html0 = body_html()
            pg.mouse.move(sb["x"] + sb["width"] * .3, sb["y"] + sb["height"] * .3)
            pg.mouse.down(); pg.mouse.move(sb["x"] + sb["width"] * .65, sb["y"] + sb["height"] * .7, steps=8); pg.mouse.up()
            pg.wait_for_timeout(500)
            report.append(f"  {ok(body_html() != html0)} drag a brush → DOM changes (if brushing enabled)")

        # ---------- tabs ----------
        tabs = pg.locator("[role=tab]")
        tn = tabs.count()
        if tn > 1:
            found_surface = True
            idx = next((i for i in range(tn)
                        if tabs.nth(i).get_attribute("aria-selected") != "true"), 1)
            park(); html0 = body_html()
            tabs.nth(idx).click(); pg.wait_for_timeout(350); park()
            report.append(f"  {ok(body_html() != html0)} click an inactive tab → panel changes ({tn} tabs)")

        # ---------- generic controls ----------
        controls = pg.locator("input[type=range], select, input[type=checkbox], "
                              "input[type=text], textarea")
        cn = controls.count(); changed = 0
        for i in range(cn):
            c = controls.nth(i); park(); html0 = body_html()
            try:
                t = c.get_attribute("type"); tag = c.evaluate("e=>e.tagName")
                if t == "text" or tag == "TEXTAREA":
                    # edit the text (drop the last word / type a word) → live recompute?
                    c.evaluate("""el => {
                        const v = (el.value || '').trim();
                        el.value = v.includes(' ') ? v.slice(0, v.lastIndexOf(' ')) : v + ' probe';
                        el.dispatchEvent(new Event('input', {bubbles: true}));
                        el.dispatchEvent(new Event('change', {bubbles: true}));
                    }""")
                elif t == "range":
                    # flip to whichever END differs from the current value (a no-op
                    # flip to min when already at min proves nothing)
                    c.evaluate("""el => {
                        const target = String(el.value) === String(el.min) ? el.max : el.min;
                        el.value = target;
                        el.dispatchEvent(new Event('input', {bubbles: true}));
                        el.dispatchEvent(new Event('change', {bubbles: true}));
                    }""")
                elif t == "checkbox":
                    c.click()
                elif tag == "SELECT":
                    c.evaluate("""el => {
                        const next = (el.selectedIndex + 1) % el.options.length;
                        el.selectedIndex = next;
                        el.dispatchEvent(new Event('input', {bubbles: true}));
                        el.dispatchEvent(new Event('change', {bubbles: true}));
                    }""")
                pg.wait_for_timeout(300)
                if body_html() != html0: changed += 1
            except Exception:
                pass
        if cn:
            found_surface = True
            report.append(f"  {ok(changed == cn)} controls react: {changed}/{cn} changed the page")

        if not found_surface:
            report.append("  ✗ NO interactive surface found (no d3 marks, no Vega marks, no "
                          "controls, no tabs) — this figure is probably static. If marks are "
                          "hand-rolled, tag them with data-probe so the probe can drive them.")
        report.append(f"  {ok(not errs)} no JS page errors" + (f" — {errs[:2]}" if errs else ""))
        br.close()
    httpd.shutdown()
    print("=== interaction probe:", fig.name, "===")
    print("\n".join(report))
    print("\nRead any ✗ above and fix — a figure that only looks right is not done.")


if __name__ == "__main__":
    main()
