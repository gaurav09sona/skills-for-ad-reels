"""Reconnaissance runner for a target site — reproducible evidence generator.

Preserves the original outputs:
  - <out>/design-references/original-{desktop,tablet,mobile}.png
  - <out>/research/snapshot-{viewport}.json
  - <out>/research/DESIGN_TOKENS.md
  - <out>/research/network-manifest.json
  - <out>/research/console-errors.txt

Adds:
  - <out>/research/report.json          — full machine-readable evidence
  - <out>/research/PROVENANCE.md        — clean-room provenance report
  - <out>/research/aria-snapshot-*.txt  — accessibility snapshots (--aria-snapshot)
  - <out>/design-references/progress-*.png — scroll-progress screenshots
  - <out>/research/trace-*.zip          — Playwright trace (--trace)

URL safety: http/https only, no embedded credentials, hostname resolution,
private/loopback/link-local/reserved/metadata addresses blocked by default
(--allow-private-network opts in for authorized internal inspection),
redirects revalidated, download byte limits, executables never fetched.

Usage:
    python inspect_site.py https://example.com ./docs
    python inspect_site.py https://example.com ./docs --browser firefox --trace --aria-snapshot
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from security import UrlSecurityError, looks_executable, redact_url, validate_url  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright not installed. Install with: pip install playwright && python -m playwright install chromium", file=sys.stderr)
    raise SystemExit(1)


EXTRACT_SCRIPT = r"""
() => {
  const cs = (el) => getComputedStyle(el);
  const root = document.documentElement;
  const body = document.body;
  const sample = (sel) => Array.from(document.querySelectorAll(sel)).slice(0, 8);
  const trim = (s, n = 80) => (s || '').replace(/\s+/g, ' ').trim().slice(0, n);

  const collectColors = () => {
    const colors = new Set();
    document.querySelectorAll('*').forEach((el) => {
      const s = cs(el);
      ['color', 'backgroundColor', 'borderColor'].forEach((p) => {
        const v = s[p];
        if (v && v !== 'rgba(0, 0, 0, 0)' && v !== 'rgb(0, 0, 0)') colors.add(v);
      });
    });
    return Array.from(colors).slice(0, 100);
  };

  const collectFonts = () => {
    const fonts = new Set();
    document.querySelectorAll('h1,h2,h3,h4,h5,h6,p,a,button,span,li').forEach((el) => {
      fonts.add(cs(el).fontFamily);
    });
    return Array.from(fonts);
  };

  const collectAssets = () => {
    const imgs = Array.from(document.querySelectorAll('img')).map((i) => i.currentSrc || i.src).filter(Boolean);
    const vids = Array.from(document.querySelectorAll('video')).map((v) => ({
      src: v.currentSrc || v.src || (v.querySelector('source') || {}).src || '',
      width: v.videoWidth, height: v.videoHeight,
      autoplay: v.autoplay, loop: v.loop, muted: v.muted, controls: v.controls,
    }));
    const canvases = Array.from(document.querySelectorAll('canvas')).map((c) => ({
      width: c.width, height: c.height,
      cssWidth: Math.round(c.getBoundingClientRect().width),
      cssHeight: Math.round(c.getBoundingClientRect().height),
    }));
    return {
      images: imgs.slice(0, 200),
      videos: vids,
      inlineSvgCount: document.querySelectorAll('svg').length,
      canvasCount: canvases.length,
      canvases,
    };
  };

  const collectSticky = () => Array.from(document.querySelectorAll('*'))
    .filter((el) => ['sticky', 'fixed'].includes(cs(el).position))
    .slice(0, 30)
    .map((el) => ({
      tag: el.tagName.toLowerCase(),
      class: trim(String(el.className), 120),
      position: cs(el).position,
      zIndex: cs(el).zIndex,
      height: Math.round(el.getBoundingClientRect().height),
    }));

  const collectHeadings = () => Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6'))
    .slice(0, 100)
    .map((el) => ({ level: Number(el.tagName[1]), text: trim(el.innerText) }));

  const collectLandmarks = () => {
    const sel = 'header,nav,main,aside,footer,section[aria-label],form,[role]';
    return Array.from(document.querySelectorAll(sel)).slice(0, 50).map((el) => ({
      tag: el.tagName.toLowerCase(),
      role: el.getAttribute('role') || null,
      label: el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || null,
    }));
  };

  const collectAnimations = () => {
    let cssAnims = [], waapiAnims = [];
    try {
      const all = document.getAnimations({ subtree: true }).slice(0, 100);
      for (const a of all) {
        const entry = {
          type: a.constructor.name,
          name: (a.animationName || (a.effect && a.effect.getKeyframes && 'keyframes')) || null,
          playState: a.playState,
          timeline: a.timeline ? a.timeline.constructor.name : null,
          target: a.effect && a.effect.target ? a.effect.target.tagName.toLowerCase() : null,
        };
        if (a.constructor.name === 'CSSAnimation' || a.constructor.name === 'CSSTransition') cssAnims.push(entry);
        else waapiAnims.push(entry);
      }
    } catch (e) { /* getAnimations unsupported */ }
    return { css: cssAnims, webAnimationsApi: waapiAnims };
  };

  const collectScrollSections = () => {
    const vh = innerHeight;
    return Array.from(document.querySelectorAll('section,div'))
      .filter((el) => el.getBoundingClientRect().height > vh * 1.5)
      .slice(0, 20)
      .map((el) => ({
        tag: el.tagName.toLowerCase(),
        class: trim(String(el.className), 120),
        heightPx: Math.round(el.getBoundingClientRect().height),
        viewportMultiple: Math.round((el.getBoundingClientRect().height / vh) * 10) / 10,
        hasStickyChild: Boolean(Array.from(el.children).find((c) => cs(c).position === 'sticky')),
      }));
  };

  const meta = {};
  document.querySelectorAll('meta[name],meta[property]').forEach((m) => {
    const k = m.getAttribute('name') || m.getAttribute('property');
    if (k && Object.keys(meta).length < 40) meta[k] = trim(m.getAttribute('content'), 200);
  });

  return {
    url: location.href,
    title: document.title,
    meta,
    viewport: { w: innerWidth, h: innerHeight, dpr: devicePixelRatio },
    documentHeight: document.documentElement.scrollHeight,
    rootBg: cs(root).backgroundColor,
    rootFont: cs(root).fontFamily,
    bodyFont: cs(body).fontFamily,
    headingSample: sample('h1,h2').map((el) => ({
      tag: el.tagName.toLowerCase(),
      text: trim(el.innerText),
      font: cs(el).fontFamily,
      size: cs(el).fontSize,
      weight: cs(el).fontWeight,
      lineHeight: cs(el).lineHeight,
      letterSpacing: cs(el).letterSpacing,
    })),
    headings: collectHeadings(),
    landmarks: collectLandmarks(),
    colors: collectColors(),
    fonts: collectFonts(),
    assets: collectAssets(),
    stickyOrFixed: collectSticky(),
    animations: collectAnimations(),
    scrollSections: collectScrollSections(),
    frameworkHints: {
      next: !!document.getElementById('__NEXT_DATA__'),
      nuxt: !!window.__NUXT__,
      angular: !!document.querySelector('[ng-version]'),
      react: !!document.querySelector('[data-reactroot]') || !!window.React,
    },
  };
};
"""


def parse_viewports(spec: str) -> list[tuple[str, int, int]]:
    parts = []
    labels = ["desktop", "tablet", "mobile", "viewport4"]
    for i, item in enumerate(spec.split(",")):
        w, h = item.lower().split("x")
        parts.append((labels[i] if i < len(labels) else f"viewport{i}", int(w), int(h)))
    return parts


def now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class ByteBudget:
    def __init__(self, max_bytes: int):
        self.max_bytes = max_bytes
        self.total = 0
        self.exceeded = False

    def add(self, n: int) -> None:
        self.total += n
        if self.total > self.max_bytes:
            self.exceeded = True


def run_browser(p, browser_name: str, args, out_dir: Path, report: dict) -> None:
    refs = out_dir / "design-references"
    research = out_dir / "research"
    refs.mkdir(parents=True, exist_ok=True)
    research.mkdir(parents=True, exist_ok=True)
    maybe_redact = redact_url if args.redact else (lambda u: u)

    browser_type = getattr(p, browser_name)
    browser = browser_type.launch()
    context_kwargs = {}
    if args.user_agent:
        context_kwargs["user_agent"] = args.user_agent
    context = browser.new_context(**context_kwargs)
    if args.trace:
        context.tracing.start(screenshots=True, snapshots=True)
    page = context.new_page()
    page.set_default_timeout(args.timeout * 1000)

    console_errors: list[str] = []
    csp_violations: list[str] = []
    network: list[dict] = []
    failed_requests: list[dict] = []
    budget = ByteBudget(args.max_download_bytes)

    def on_console(msg):
        text = msg.text
        if "Content Security Policy" in text or "Refused to" in text:
            csp_violations.append(text[:500])
        if msg.type == "error":
            console_errors.append(f"error: {text[:500]}")

    page.on("pageerror", lambda exc: console_errors.append(f"pageerror: {str(exc)[:500]}"))
    page.on("console", on_console)
    page.on("requestfailed", lambda req: failed_requests.append({
        "url": maybe_redact(req.url), "resourceType": req.resource_type,
        "failure": req.failure or "unknown",
    }))

    def on_route(route):
        req = route.request
        if looks_executable(req.url):
            failed_requests.append({"url": maybe_redact(req.url), "resourceType": req.resource_type,
                                    "failure": "blocked: executable download"})
            return route.abort()
        if budget.exceeded and req.resource_type not in ("document", "script", "stylesheet"):
            failed_requests.append({"url": maybe_redact(req.url), "resourceType": req.resource_type,
                                    "failure": "blocked: --max-download-bytes exceeded"})
            return route.abort()
        return route.continue_()

    page.route("**/*", on_route)

    def on_response(response):
        req = response.request
        headers = response.headers
        size = int(headers.get("content-length") or 0)
        budget.add(size)
        entry = {
            "url": maybe_redact(response.url),
            "type": req.resource_type,
            "status": response.status,
            "mimeType": headers.get("content-type", ""),
            "bytes": size or None,
            "cacheControl": headers.get("cache-control"),
            "initiator": maybe_redact(req.header_value("referer") or "") or None,
            "isNavigation": req.is_navigation_request(),
        }
        if len(network) < 2000:
            network.append(entry)

    page.on("response", on_response)

    first_viewport_data = None
    viewport_snapshots = {}
    redirect_chain: list[str] = []
    final_url = args.url

    for label, vw, vh in args.viewport_list:
        page.set_viewport_size({"width": vw, "height": vh})
        response = page.goto(args.url, wait_until="networkidle", timeout=args.timeout * 1000)
        page.wait_for_timeout(args.wait_after_load)

        # Revalidate every redirect hop against the safety policy.
        if response is not None and not redirect_chain:
            req = response.request
            hops = []
            while req is not None:
                hops.append(req.url)
                req = req.redirected_from
            redirect_chain = list(reversed(hops))
            for hop in redirect_chain:
                validate_url(hop, allow_private=args.allow_private_network)
            final_url = response.url
            validate_url(final_url, allow_private=args.allow_private_network)

        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        shot = refs / (f"original-{label}.png" if browser_name == "chromium" else f"original-{label}-{browser_name}.png")
        page.screenshot(path=str(shot), full_page=True)
        print(f"[recon] {browser_name} {label} screenshot -> {shot}", file=sys.stderr)

        data = page.evaluate(EXTRACT_SCRIPT)
        if first_viewport_data is None:
            first_viewport_data = data
        viewport_snapshots[label] = data
        if browser_name == "chromium":
            (research / f"snapshot-{label}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

        if args.aria_snapshot and browser_name == "chromium":
            try:
                aria = page.locator("body").aria_snapshot()
                (research / f"aria-snapshot-{label}.txt").write_text(aria, encoding="utf-8")
            except Exception as exc:  # older Playwright without aria_snapshot
                (research / f"aria-snapshot-{label}.txt").write_text(f"(unavailable: {exc})", encoding="utf-8")

    # Scroll-progress screenshots when the page looks like a scroll experience.
    scrolly = first_viewport_data and (
        first_viewport_data["documentHeight"] > first_viewport_data["viewport"]["h"] * 2
        or first_viewport_data["assets"]["canvasCount"] > 0
        or bool(first_viewport_data["scrollSections"])
    )
    if scrolly and args.scroll_steps > 0 and browser_name == "chromium":
        label, vw, vh = args.viewport_list[0]
        page.set_viewport_size({"width": vw, "height": vh})
        for i in range(args.scroll_steps + 1):
            pct = i / args.scroll_steps
            page.evaluate(
                "(p) => window.scrollTo(0, (document.documentElement.scrollHeight - innerHeight) * p)", pct)
            page.wait_for_timeout(400)
            page.screenshot(path=str(refs / f"progress-{int(pct * 100):03d}.png"))
        print(f"[recon] scroll-progress screenshots at {args.scroll_steps + 1} positions", file=sys.stderr)

    if args.trace:
        trace_path = research / f"trace-{browser_name}.zip"
        context.tracing.stop(path=str(trace_path))
        print(f"[recon] trace -> {trace_path}", file=sys.stderr)

    browser_version = browser.version
    browser.close()

    # Mixed content: http subresources on an https page.
    mixed = [n["url"] for n in network
             if final_url.startswith("https://") and n["url"].startswith("http://")]

    if browser_name == "chromium":
        (research / "network-manifest.json").write_text(json.dumps(network, indent=2), encoding="utf-8")
        (research / "console-errors.txt").write_text("\n".join(console_errors) or "(none)", encoding="utf-8")
        if first_viewport_data:
            write_token_summary(first_viewport_data, research)

    report["browsers"][browser_name] = {
        "browserVersion": browser_version,
        "finalUrl": maybe_redact(final_url),
        "redirectChain": [maybe_redact(u) for u in redirect_chain],
        "viewports": viewport_snapshots,
        "network": {
            "assets": network,
            "totalTrackedBytes": budget.total,
            "byteBudget": args.max_download_bytes,
            "budgetExceeded": budget.exceeded,
        },
        "failedRequests": failed_requests,
        "consoleErrors": console_errors,
        "cspViolations": csp_violations,
        "mixedContent": mixed,
    }


def run(args, out_dir: Path) -> None:
    try:
        import playwright
        pw_version = getattr(playwright, "__version__", "unknown")
    except Exception:
        pw_version = "unknown"

    browsers = ["chromium", "firefox", "webkit"] if args.browser == "all" else [args.browser]

    report: dict = {
        "schemaVersion": 1,
        "tool": {"name": "parallax-web-design/inspect_site", "playwrightVersion": pw_version},
        "requestedUrl": redact_url(args.url) if args.redact else args.url,
        "capturedAt": now_utc(),
        "options": {
            "viewports": [f"{w}x{h}" for _, w, h in args.viewport_list],
            "browsers": browsers,
            "timeoutSeconds": args.timeout,
            "maxPages": args.max_pages,
            "maxDownloadBytes": args.max_download_bytes,
            "allowPrivateNetwork": args.allow_private_network,
            "redacted": args.redact,
            "scrollSteps": args.scroll_steps,
            "waitAfterLoadMs": args.wait_after_load,
        },
        "browsers": {},
    }

    with sync_playwright() as p:
        for browser_name in browsers:
            run_browser(p, browser_name, args, out_dir, report)

    research = out_dir / "research"
    (research / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_provenance(report, research)
    print(f"[recon] report -> {research / 'report.json'}", file=sys.stderr)
    print(f"[recon] done — artifacts under {out_dir}", file=sys.stderr)


def write_provenance(report: dict, research: Path) -> None:
    lines = [
        "# Provenance — clean-room evidence classification",
        "",
        f"Captured: {report['capturedAt']}  |  Source: {report['requestedUrl']}",
        "",
        "## Categories",
        "",
        "| Category | What it covers | Where |",
        "|---|---|---|",
        "| Observed facts | Layout metrics, computed styles, animation inventories, heading/landmark structure | `report.json`, `snapshot-*.json` |",
        "| Downloaded public assets | Publicly served images/fonts listed in the network manifest (not re-hosted by this tool) | `network-manifest.json` |",
        "| Inferred design tokens | Colors/typography/spacing summarized from computed styles | `DESIGN_TOKENS.md` |",
        "| Generated implementation decisions | Any component specs, code, or architecture the agent writes from this evidence | `components/*.spec.md`, project code |",
        "| User-provided materials | Videos, brand assets, and copy supplied by the user | project inputs |",
        "| Excluded / protected materials | Everything in the warning list below — never reproduced automatically | — |",
        "",
        "## Do NOT automatically reproduce",
        "",
        "- Trademarks (names, logos, brand marks)",
        "- Copyrighted copywriting or imagery",
        "- Proprietary source code (minified bundles included)",
        "- Authentication-protected content",
        "- Customer data of any kind",
        "- Tracking identifiers or analytics beacons",
        "- Licensed fonts without permission — substitute a permissively licensed equivalent",
        "",
        "Use the *structure and pattern* of what was observed; rebuild the",
        "*identity* (copy, art, brand) from materials the user owns or licenses.",
        "",
    ]
    (research / "PROVENANCE.md").write_text("\n".join(lines), encoding="utf-8")


def write_token_summary(data: dict, research: Path) -> None:
    lines = [
        "# Design Tokens — extracted",
        "",
        f"Source: {data['url']}",
        f"Viewport at capture: {data['viewport']['w']}x{data['viewport']['h']} @ DPR {data['viewport']['dpr']}",
        f"Document height: {data['documentHeight']}px",
        "",
        "## Framework hints",
    ]
    for k, v in data["frameworkHints"].items():
        if v:
            lines.append(f"- {k}: yes")
    lines += ["", "## Root", f"- background: {data['rootBg']}", f"- font (html): {data['rootFont']}", f"- font (body): {data['bodyFont']}", ""]
    lines.append("## Heading samples")
    for h in data["headingSample"]:
        lines.append(f"- `{h['tag']}` size={h['size']} weight={h['weight']} lh={h['lineHeight']} ls={h['letterSpacing']} — \"{h['text']}\"")
    lines.append("")
    lines.append("## Colors in use (top 100)")
    for c in data["colors"]:
        lines.append(f"- {c}")
    lines.append("")
    lines.append("## Font families in use")
    for f in data["fonts"]:
        lines.append(f"- {f}")
    lines.append("")
    lines.append("## Sticky / fixed elements")
    for s in data["stickyOrFixed"]:
        lines.append(f"- {s['tag']}.{s['class']} ({s['position']}, z={s['zIndex']})")
    lines.append("")
    lines.append("## Scroll sections (taller than 150% viewport)")
    for s in data.get("scrollSections", []):
        sticky = " + sticky child" if s.get("hasStickyChild") else ""
        lines.append(f"- {s['tag']}.{s['class']} — {s['viewportMultiple']}x viewport{sticky}")
    lines.append("")
    lines.append("## Asset inventory")
    lines.append(f"- Images: {len(data['assets']['images'])}")
    lines.append(f"- Videos: {len(data['assets']['videos'])}")
    lines.append(f"- Inline SVGs: {data['assets']['inlineSvgCount']}")
    lines.append(f"- Canvas elements: {data['assets']['canvasCount']}")
    for c in data["assets"].get("canvases", []):
        lines.append(f"  - canvas {c['width']}x{c['height']} (css {c['cssWidth']}x{c['cssHeight']})")
    (research / "DESIGN_TOKENS.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a target site and dump design tokens, assets, screenshots, and a reproducible evidence report.")
    parser.add_argument("url")
    parser.add_argument("out_dir", type=Path, help="docs/ root for the target project")
    parser.add_argument("--viewports", default="1440x900,768x1024,390x844")
    parser.add_argument("--wait-ms", type=int, default=1500, help="extra wait after networkidle (alias of --wait-after-load)")
    parser.add_argument("--wait-after-load", type=int, default=None, help="ms to wait after load for animations to settle")
    parser.add_argument("--browser", choices=["chromium", "firefox", "webkit", "all"], default="chromium")
    parser.add_argument("--trace", action="store_true", help="record a Playwright trace zip")
    parser.add_argument("--aria-snapshot", action="store_true", help="write accessibility-tree snapshots")
    parser.add_argument("--timeout", type=int, default=60, help="navigation timeout in seconds (default 60)")
    parser.add_argument("--max-pages", type=int, default=1, help="reserved for multi-page crawls (default 1, conservative single page)")
    parser.add_argument("--max-download-bytes", type=int, default=100 * 1024 * 1024, help="stop fetching subresources past this many bytes (default 100 MiB)")
    parser.add_argument("--allow-private-network", action="store_true", help="permit inspecting localhost/private addresses you are authorized to test")
    parser.add_argument("--redact", action="store_true", help="strip query strings from URLs in reports")
    parser.add_argument("--user-agent", default=None, help="override the browser user agent")
    parser.add_argument("--scroll-steps", type=int, default=4, help="progress screenshots for scroll experiences (default 4 -> 0/25/50/75/100%%)")
    args = parser.parse_args()

    args.viewport_list = parse_viewports(args.viewports)
    if args.wait_after_load is None:
        args.wait_after_load = args.wait_ms
    if args.max_pages != 1:
        print("[recon] note: multi-page crawling is not implemented yet; inspecting 1 page", file=sys.stderr)

    try:
        validate_url(args.url, allow_private=args.allow_private_network)
    except UrlSecurityError as exc:
        raise SystemExit(f"URL rejected: {exc}")

    run(args, args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
