#!/usr/bin/env python3
"""Map the existing UI of a project so a redesign builds on it instead of starting over.

Walks a codebase (any web or app stack) and writes a Markdown report with:
pages grouped by role (home, login, signup, store, product, cart, checkout,
account...), shared chrome (layouts, header, footer), components, and the design
language in use: colors, fonts, type sizes, radius, shadows, spacing, breakpoints,
motion, dark mode, locale/RTL/currency, accessibility signals, brand assets and
copy samples.

The report is a map, not the territory: it tells you which files to read in full
and which values recur. Read the flagship pages and, when you can, look at them
rendered before deciding anything.

Usage:
  python scan_ui.py <project_dir> [--out ui-scan.md] [--top 12]
"""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

SKIP_DIRS = {
    "node_modules", ".git", ".hg", ".svn", "dist", "build", "out", ".next", ".nuxt", ".output",
    ".svelte-kit", ".astro", ".turbo", ".cache", ".parcel-cache", ".vercel", ".netlify", "coverage",
    "vendor", ".venv", "venv", "env", "__pycache__", ".pytest_cache", "target", "Pods", ".dart_tool",
    ".idea", ".vscode", "storage", "bower_components", ".expo", ".gradle", "DerivedData", "tmp",
}
STYLE_EXT = {".css", ".scss", ".sass", ".less", ".styl", ".pcss"}
MARKUP_EXT = {
    ".html", ".htm", ".vue", ".svelte", ".astro", ".jsx", ".tsx", ".js", ".ts", ".mjs", ".cjs",
    ".php", ".erb", ".njk", ".hbs", ".liquid", ".twig", ".jinja", ".j2", ".dart", ".mdx", ".cshtml",
    ".razor", ".swift", ".kt",
}
ASSET_EXT = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".ico", ".gif", ".avif"}
MAX_FILES, MAX_BYTES = 6000, 1_500_000

# Ordered: the first role whose pattern matches the lowercased relative path wins.
ROLE_RULES = [
    ("error", r"(^|/)(404|500|not-?found|error)(\.|/|$)"),
    ("admin", r"(^|/)admin(/|\.|-|_|$)"),
    ("login", r"log-?in|sign-?in"),
    ("signup", r"sign-?up|register|create-?account|(^|/)join(/|\.|$)"),
    ("auth (other)", r"forgot|reset-?password|verify|otp|(^|/)auth(/|\.|$)|password"),
    ("checkout", r"checkout|payment|thank-?you|order-?(success|confirm)|confirmation"),
    ("cart", r"(^|/|-|_)(cart|basket|bag)(/|\.|-|_|$)"),
    ("product detail", r"products?/(\[|:|_|\{)|product-?(detail|page|view)|(^|/)product\.|\[(slug|id|handle)\]"),
    ("store / catalog", r"shop|store|products?|catalog|catalogue|collections?|categor|(^|/)menu|browse|listing|search"),
    ("account", r"account|profile|settings|dashboard|(^|/)orders|wishlist|favou?rites"),
    ("content", r"about|contact|blog|(^|/)posts?(/|\.)|article|faq|help|support|terms|privacy|legal|news|pricing"),
]
ROLE_ORDER = ["home", "login", "signup", "auth (other)", "store / catalog", "product detail", "cart",
              "checkout", "account", "content", "error", "admin", "other"]
PAGE_ROOTS = {"", "app", "pages", "src/app", "src/pages", "src/routes", "routes", "templates", "views",
              "resources/views", "app/views", "public", "src", "www", "site", "lib/screens", "lib/pages"}
CHROME_RE = re.compile(r"(^|/)(_app|_document|app|layout|root|base|master|default|header|navbar|nav|navigation|"
                       r"topbar|footer|sidebar|shell|main-layout|mainlayout)\.[a-z.]+$", re.I)


def norm_path(p):
    return p.replace("\\", "/")


def is_page(rel):
    r = rel.lower()
    name = os.path.basename(r)
    if name.startswith("_") or "/api/" in f"/{r}" or ".test." in name or ".spec." in name or ".stories." in name:
        return False
    if re.search(r"(^|/)app/(.+/)?page\.(t|j)sx?$|(^|/)app/page\.(t|j)sx?$", r):
        return True
    if re.search(r"\+page\.svelte$", r):
        return True
    if re.search(r"(^|/)(pages|views|screens|routes)/", r) and re.search(r"\.(t|j)sx?$|\.vue$|\.svelte$|\.astro$|\.mdx$|\.dart$", r):
        return True
    if r.endswith((".html", ".htm", ".blade.php", ".erb", ".njk", ".hbs", ".liquid", ".twig", ".jinja", ".cshtml")):
        return "/partials/" not in f"/{r}" and "/components/" not in f"/{r}" and not CHROME_RE.search(r)
    if r.endswith(".dart") and re.search(r"(_screen|_page|_view)\.dart$", r):
        return True
    return False


def role_of(rel):
    r = rel.lower()
    for role, pattern in ROLE_RULES:
        if re.search(pattern, r):
            return role
    stem = re.sub(r"\.(blade\.php|[a-z0-9]+)$", "", os.path.basename(r))
    parent = os.path.dirname(r)
    parent = re.sub(r"/\([^/]+\)$", "", parent)  # Next.js route groups like app/(marketing)
    if stem in {"home", "homepage", "landing", "welcome", "home_screen", "home_page", "homescreen"}:
        return "home"
    if stem in {"index", "page", "+page"} and parent in PAGE_ROOTS:
        return "home"
    return "other"


def walk(root):
    files, skipped = [], 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            path = os.path.join(dirpath, name)
            ext = os.path.splitext(name)[1].lower()
            if ".min." in name or name.endswith((".lock", "-lock.json", ".map")):
                continue
            if ext in STYLE_EXT | MARKUP_EXT | ASSET_EXT or name in {"package.json", "pubspec.yaml", "composer.json",
                                                                      "manifest.json", "site.webmanifest",
                                                                      "manifest.webmanifest", "components.json",
                                                                      "Gemfile", "requirements.txt", "manage.py"} \
                    or (ext == ".json" and re.search(r"(locales?|lang|i18n|messages|translations)", dirpath, re.I)):
                files.append(path)
                if len(files) >= MAX_FILES:
                    return files, True
            else:
                skipped += 1
    return files, False


def read(path):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return ""
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def norm_hex(h):
    h = h.lower()
    if len(h) in (4, 5):
        h = "#" + "".join(c * 2 for c in h[1:])
    return h


def top(counter, n, fmt="{k} ({v})"):
    return ", ".join(fmt.format(k=k, v=v) for k, v in counter.most_common(n)) or "none found"


def first_value(v):
    return re.sub(r"\s+", " ", v).strip()[:90]


DEPS = {
    "Framework": ["next", "react", "vue", "nuxt", "svelte", "@sveltejs/kit", "@angular/core", "astro", "@remix-run/react",
                  "gatsby", "solid-js", "preact", "vite", "react-native", "expo", "@ionic/react", "electron"],
    "Styling and UI kit": ["tailwindcss", "styled-components", "@emotion/react", "sass", "@vanilla-extract/css",
                           "@mui/material", "@chakra-ui/react", "antd", "bootstrap", "react-bootstrap", "@radix-ui/react-dialog",
                           "@headlessui/react", "daisyui", "@mantine/core", "flowbite", "vuetify", "primevue",
                           "@nextui-org/react", "class-variance-authority", "bulma"],
    "Motion and 3D": ["framer-motion", "motion", "gsap", "@react-spring/web", "lottie-web", "lottie-react",
                      "@lottiefiles/react-lottie-player", "@rive-app/react-canvas", "three", "@react-three/fiber",
                      "@splinetool/react-spline", "aos", "animejs", "swiper", "embla-carousel-react", "lenis",
                      "@studio-freight/lenis", "locomotive-scroll"],
    "Icons": ["lucide-react", "lucide-vue-next", "@heroicons/react", "react-icons", "@fortawesome/fontawesome-svg-core",
              "@phosphor-icons/react", "@tabler/icons-react", "@iconify/react", "bootstrap-icons", "remixicon"],
    "i18n": ["next-intl", "react-i18next", "i18next", "vue-i18n", "@nuxtjs/i18n", "next-i18next", "@lingui/core",
             "svelte-i18n", "react-intl"],
    "Forms and commerce": ["react-hook-form", "formik", "zod", "yup", "vee-validate", "stripe", "@stripe/stripe-js",
                           "@shopify/hydrogen", "@paypal/react-paypal-js", "@supabase/supabase-js", "next-auth",
                           "@clerk/nextjs", "firebase"],
}


def stack(root, texts):
    out = []
    pkg_path = os.path.join(root, "package.json")
    if os.path.exists(pkg_path):
        try:
            pkg = json.loads(read(pkg_path) or "{}")
        except json.JSONDecodeError:
            pkg = {}
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
        for group, names in DEPS.items():
            found = [f"{n} {deps[n]}" for n in names if n in deps]
            if found:
                out.append(f"- **{group}:** {', '.join(found)}")
    if os.path.exists(os.path.join(root, "components.json")):
        out.append("- **shadcn/ui** (components.json present)")
    for marker, label in [("pubspec.yaml", "Flutter / Dart"), ("composer.json", "PHP (Composer; Laravel if artisan exists)"),
                          ("manage.py", "Django"), ("Gemfile", "Ruby (Rails?)"), ("requirements.txt", "Python")]:
        if os.path.exists(os.path.join(root, marker)):
            out.append(f"- **{label}** ({marker})")
    css_files = sum(1 for p in texts if os.path.splitext(p)[1].lower() in STYLE_EXT)
    out.append(f"- Stylesheets scanned: {css_files}")
    return out or ["- No package manifest found; judge the stack from the files below."]


def tailwind_config(root):
    for name in ["tailwind.config.ts", "tailwind.config.js", "tailwind.config.cjs", "tailwind.config.mjs"]:
        p = os.path.join(root, name)
        if os.path.exists(p):
            text = read(p)
            m = re.search(r"theme\s*:\s*\{", text)
            snippet = text[m.start():m.start() + 2500] if m else text[:1500]
            return name, snippet
    return None, None


def extract_text_samples(text, limit=6):
    samples = []
    for tag in ("h1", "h2", "button", "label"):
        for m in re.finditer(rf"<{tag}\b[^>]*>(.*?)</{tag}>", text, re.S | re.I):
            inner = re.sub(r"<[^>]+>|\{[^}]*\}", " ", m.group(1))
            inner = re.sub(r"\s+", " ", inner).strip()
            if 1 < len(inner) <= 80:
                samples.append(f"{tag}: {inner}")
    for m in re.finditer(r"placeholder=[\"']([^\"']{2,60})[\"']", text):
        samples.append(f"placeholder: {m.group(1)}")
    seen, unique = set(), []
    for s in samples:
        if s not in seen:
            seen.add(s)
            unique.append(s)
    return unique[:limit]


def scan(root, n):
    root = os.path.abspath(root)
    paths, truncated = walk(root)
    texts = {}
    assets = []
    for p in paths:
        ext = os.path.splitext(p)[1].lower()
        if ext in ASSET_EXT:
            assets.append(p)
        else:
            texts[p] = read(p)
    rel = {p: norm_path(os.path.relpath(p, root)) for p in paths}

    # Pages, components and shared chrome
    pages = defaultdict(list)
    comps = defaultdict(list)
    chrome = []
    for p in texts:
        r = rel[p]
        if CHROME_RE.search(r) and not r.endswith(".json"):
            chrome.append(r)
        if is_page(r):
            pages[role_of(r)].append(r)
        elif re.search(r"(^|/)(components?|ui|widgets|partials|includes|shared)/", r.lower()):
            comps[role_of(r)].append(r)
    routes = Counter()
    for p, t in texts.items():
        if os.path.splitext(p)[1].lower() in {".js", ".jsx", ".ts", ".tsx", ".vue", ".php", ".py", ".dart"}:
            for m in re.finditer(r"""(?:\bpath\s*[=:]\s*|Route::(?:get|view|any|match|post)\(\s*|@app\.route\(\s*|GoRoute\([^)]*path:\s*)["'](/[^"'\s]*)["']""", t):
                routes[m.group(1)] += 1

    # Design language
    style_texts = {p: t for p, t in texts.items() if os.path.splitext(p)[1].lower() in STYLE_EXT}
    markup_texts = {p: t for p, t in texts.items() if p not in style_texts}
    style_like = list(style_texts.values()) + [
        "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", t, re.S | re.I)) for t in markup_texts.values()
    ]
    css = "\n".join(style_like)
    everything = "\n".join(texts.values())
    markup = "\n".join(markup_texts.values())

    custom_props = {}
    prop_counts = Counter()
    for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;{}]+);", css):
        custom_props.setdefault(m.group(1), first_value(m.group(2)))
        prop_counts[m.group(1)] += 1
    var_uses = Counter(re.findall(r"var\((--[\w-]+)", everything))
    scss_vars = {}
    for m in re.finditer(r"^\s*\$([\w-]+)\s*:\s*([^;]+);", css, re.M):
        scss_vars.setdefault(m.group(1), first_value(m.group(2)))

    colors = Counter()
    for m in re.finditer(r"(?<![&\w])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])", everything):
        h = m.group(1)
        if len(h) in (3, 4) and not re.search(r"\d", h):
            continue
        before = everything[max(0, m.start() - 2):m.start()]
        if re.search(r"[\w/]$", before):  # url fragments like page#abc
            continue
        colors[norm_hex("#" + h)] += 1
    for m in re.finditer(r"Color\(0x([0-9a-fA-F]{8})\)", everything):
        colors["#" + m.group(1)[2:].lower()] += 1
    func_colors = Counter(re.sub(r"\s+", " ", c) for c in re.findall(r"(?:rgba?|hsla?|oklch|oklab|lch|lab)\([^)]{3,60}\)", everything))
    tw_colors = Counter(re.findall(r"(?<![\w-])(?:bg|text|border|ring|from|to|via|fill|stroke|outline|divide)-((?:[a-z]+-)?[a-z]+-\d{2,3}|white|black|transparent|primary|secondary|accent|muted|foreground|background|destructive|brand(?:-[a-z0-9]+)?)(?![\w-])", markup))

    def resolve(value, depth=0):
        """Swap var(--x) for the token's value so recurring values show through."""
        def sub(m):
            fallback = (m.group(2) or "").strip()
            return custom_props.get(m.group(1), fallback or m.group(0))
        out = re.sub(r"var\((--[\w-]+)\s*(?:,\s*([^()]*))?\)", sub, value)
        return resolve(out, depth + 1) if "var(" in out and out != value and depth < 3 else out

    font_first = Counter()
    for m in re.finditer(r"font-family\s*:\s*([^;}{]+)", css):
        fam = resolve(m.group(1)).split(",")[0].strip().strip("'\"")
        if fam and not fam.startswith("var("):
            font_first[fam] += 1
    for k, v in custom_props.items():
        if re.search(r"font|family|typeface", k, re.I) and not re.match(r"^[\d.]+(rem|px|em|%)?$", v):
            font_first[v.split(",")[0].strip().strip("'\"") + f" (token {k})"] += 1
    web_fonts = Counter()
    for m in re.finditer(r"fonts\.googleapis\.com/css2?\?([^\"')\s>]+)", everything):
        for fam in re.findall(r"family=([^&:]+)", m.group(1)):
            web_fonts[fam.replace("+", " ") + " (Google Fonts)"] += 1
    for m in re.finditer(r"import\s*\{([^}]+)\}\s*from\s*['\"]next/font/google['\"]", everything):
        for fam in m.group(1).split(","):
            fam = fam.strip().split(" as ")[0].replace("_", " ")
            if fam:
                web_fonts[fam + " (next/font)"] += 1
    for fam in re.findall(r"@fontsource(?:-variable)?/([\w-]+)", everything):
        web_fonts[fam.replace("-", " ").title() + " (@fontsource)"] += 1
    for fam in re.findall(r"fontFamily:\s*['\"]([^'\"]+)['\"]", everything):
        web_fonts[fam + " (fontFamily)"] += 1
    for fam in re.findall(r"GoogleFonts\.(\w+)\(", everything):
        web_fonts[fam + " (google_fonts)"] += 1

    css_rules = re.sub(r"@media[^{]*\{", "{", css)  # keep media-query preludes out of declarations

    def decl(prop, src=css_rules):
        return Counter(first_value(v) for v in re.findall(rf"(?<![\w-]){prop}\s*:\s*([^;}}{{]+)", src))

    tw = lambda pattern: Counter(re.findall(pattern, markup))  # noqa: E731

    font_sizes, weights, line_heights, tracking = decl("font-size"), decl("font-weight"), decl("line-height"), decl("letter-spacing")
    tw_text = tw(r"(?<![\w-])text-(xs|sm|base|lg|xl|[2-9]xl|\[[^\]]+\])(?![\w-])")
    tw_weight = tw(r"(?<![\w-])font-(thin|extralight|light|normal|medium|semibold|bold|extrabold|black)(?![\w-])")
    radius, shadows = decl("border-radius"), decl("box-shadow")
    tw_round = tw(r"(?<![\w-])(rounded(?:-(?:none|sm|md|lg|xl|2xl|3xl|full|\[[^\]]+\]))?)(?![\w-])")
    tw_shadow = tw(r"(?<![\w-])(shadow(?:-(?:sm|md|lg|xl|2xl|inner|none|\[[^\]]+\]))?)(?![\w-])")
    spacing_css = Counter()
    for prop in ("padding", "margin", "gap"):
        spacing_css.update(decl(prop))
    tw_space = tw(r"(?<![\w-])(?:p|px|py|pt|pb|pl|pr|ps|pe|m|mx|my|mt|mb|ml|mr|gap|gap-x|gap-y|space-x|space-y)-(\d+(?:\.5)?)(?![\w-])")
    max_w = decl("max-width")
    tw_maxw = tw(r"(?<![\w-])max-w-([\w\[\]#.%-]+)")
    media = Counter(f"{a}-width {first_value(b)}" for a, b in re.findall(r"@media[^{]*?\((min|max)-width\s*:\s*([^)]+)\)", css))
    tw_bp = tw(r"(?<![\w-])(sm|md|lg|xl|2xl):[\w\[]")

    motion_raw = re.findall(r"(?<![\w-])(?:transition|animation)(?:-[a-z-]+)?\s*:\s*([^;}{]+)", css_rules)
    motion_decls = Counter(first_value(v) for v in motion_raw)
    durations = Counter()
    easings = Counter()
    for v in motion_raw:
        v = resolve(v)
        for num, unit in re.findall(r"(?<![\w.(,-])(\d*\.?\d+)(ms|s)\b", v):
            durations[f"{round(float(num) * (1000 if unit == 's' else 1))}ms"] += 1
        easings.update(re.sub(r"\s+", " ", e) for e in re.findall(r"cubic-bezier\([^)]+\)|ease-in-out|ease-out|ease-in|\bease\b|\blinear\b|steps\([^)]+\)", v))
    keyframes = Counter(re.findall(r"@keyframes\s+([\w-]+)", css))
    tw_motion = tw(r"(?<![\w-])((?:duration|delay)-\d+|ease-(?:in|out|in-out|linear|\[[^\]]+\])|animate-[\w-]+|transition(?:-(?:all|colors|opacity|shadow|transform))?)(?![\w-])")
    js_motion = Counter()
    motion_files = Counter()
    for p, t in markup_texts.items():
        if re.search(r"from\s+['\"](framer-motion|motion/react|motion)['\"]", t):
            motion_files["framer-motion / motion"] += 1
        if re.search(r"\bgsap\.", t):
            motion_files["gsap"] += 1
        for d in re.findall(r"\bduration\s*:\s*(\d*\.?\d+)", t):
            js_motion[f"duration {d}"] += 1
        for e in re.findall(r"\bease\s*:\s*(\[[^\]]+\]|['\"][\w.()-]+['\"])", t):
            js_motion[f"ease {e}"] += 1
        for d in re.findall(r"Duration\(milliseconds:\s*(\d+)\)", t):
            js_motion[f"Duration {d}ms"] += 1
        for c in re.findall(r"Curves\.(\w+)", t):
            js_motion[f"Curves.{c}"] += 1
    reduced = len(re.findall(r"prefers-reduced-motion|useReducedMotion|motion-reduce:|motion-safe:|disableAnimations", everything))
    dark = len(re.findall(r"prefers-color-scheme:\s*dark|\.dark[\s{,]|\[data-theme=['\"]?dark|(?<![\w-])dark:[\w\[]|darkMode|ThemeMode\.dark|brightness:\s*Brightness\.dark", everything))

    rtl = len(re.findall(r"dir=[\"']rtl[\"']|\[dir=[\"']?rtl|(?<![\w-])rtl:[\w\[]|TextDirection\.rtl|direction\s*:\s*rtl", everything))
    langs = Counter(re.findall(r"\blang=[\"']([a-zA-Z]{2,3}(?:-[a-zA-Z]{2,4})?)[\"']", markup))
    locale_files = sorted({os.path.splitext(os.path.basename(p))[0] for p in texts
                           if re.search(r"(locales?|lang|i18n|messages|translations)[\\/]", p, re.I)
                           and re.fullmatch(r"[a-z]{2,3}(?:[-_][A-Za-z]{2,4})?", os.path.splitext(os.path.basename(p))[0])})
    intl = len(re.findall(r"Intl\.NumberFormat|toLocaleString\(|NumberFormat\.currency|number_format\(", everything))
    currencies = Counter(re.findall(r"\b(USD|EUR|GBP|KWD|SAR|AED|QAR|BHD|OMR|EGP|JOD|TRY|INR|JPY|CAD|AUD|CHF|SEK|NOK|MAD|NGN|ZAR)\b", markup))
    prices = Counter(re.findall(r"(?:(?<![\w$])[$€£¥](?=\d)\s?\d[\d,]*(?:\.\d{1,3})?|\b(?:USD|EUR|GBP|KWD|SAR|AED|EGP|QAR|BHD|OMR)\s?\d[\d,]*(?:\.\d{1,3})?|\d[\d,]*(?:\.\d{1,3})?\s?(?:€|KWD|SAR|AED|EGP|د\.ك|ر\.س|د\.إ|ج\.م))", markup))

    outline_none = len(re.findall(r"outline\s*:\s*(?:none|0)\b|(?<![\w-])outline-none(?![\w-])", everything))
    focus_styles = len(re.findall(r":focus-visible|:focus\b|(?<![\w-])focus(?:-visible)?:[\w\[]", everything))
    imgs = len(re.findall(r"<img\b", markup, re.I))
    imgs_alt = len(re.findall(r"<img\b[^>]*\balt=", markup, re.I))
    aria = len(re.findall(r"\baria-[a-z]+=", markup))
    sr_only = len(re.findall(r"sr-only|visually-hidden|screen-reader-text", everything))
    labels = len(re.findall(r"<label\b", markup, re.I))
    inputs = len(re.findall(r"<input\b(?![^>]*type=[\"']hidden)", markup, re.I))

    brand = sorted(rel[p] for p in assets if re.search(r"logo|brand|favicon|og[-_]?image|apple-touch|icon-\d+|mark", rel[p], re.I))
    theme_color = sorted(set(re.findall(r"<meta[^>]+name=[\"']theme-color[\"'][^>]+content=[\"']([^\"']+)", markup)))
    manifest = [rel[p] for p in texts if os.path.basename(p) in {"manifest.json", "site.webmanifest", "manifest.webmanifest"}]

    # Report
    name = os.path.basename(root.rstrip("\\/"))
    L = [f"# UI scan: {name}", "",
         f"Scanned {len(texts)} source files and {len(assets)} image assets under `{root}`"
         + (" (stopped at the file limit; scan a subfolder for the rest)" if truncated else "") + ".",
         "This is a map, not the design: read the flagship pages in full and look at them rendered "
         "before deciding anything. Counts show how often a value recurs, which is how you tell the "
         "system from the one-offs.", "",
         "## Stack", *stack(root, texts), ""]

    L += ["## Pages by role", ""]
    read_first = []
    for role in ROLE_ORDER:
        items = sorted(pages.get(role, []), key=lambda r: (len(r), r))
        related = sorted(comps.get(role, []), key=lambda r: (len(r), r)) if role not in {"other", "content"} else []
        if not items and not related:
            continue
        L.append(f"**{role}**: " + (", ".join(f"`{r}`" for r in items[:12]) or "no page file"))
        if len(items) > 12:
            L[-1] += f" (+{len(items) - 12} more)"
        if related:
            L.append(f"  related components: " + ", ".join(f"`{r}`" for r in related[:8]))
        if role not in {"other", "error", "admin"}:
            if items:
                read_first.append(items[0])
            if related:
                read_first.append(related[0])
    if routes:
        L += ["", "Routes declared in code: " + ", ".join(f"`{r}`" for r, _ in routes.most_common(40))]
    missing = [r for r in ("home", "login", "signup", "store / catalog", "product detail", "cart", "checkout")
               if not pages.get(r) and not comps.get(r)]
    if missing:
        L += ["", "Not found as files (may be client-side routes, modals, or not built yet): " + ", ".join(missing)]
    L += ["", "**Read these in full first:** " + (", ".join(f"`{r}`" for r in dict.fromkeys(read_first)) or "no obvious pages; start from the shared chrome"), ""]

    L += ["## Shared chrome (layouts, header, nav, footer)", ", ".join(f"`{r}`" for r in sorted(set(chrome))[:20]) or "none found", ""]
    all_comps = sorted({os.path.splitext(os.path.basename(r))[0] for v in comps.values() for r in v})
    L += ["## Components", f"{len(all_comps)} component files: " + (", ".join(all_comps[:80]) or "none found")
          + (" ..." if len(all_comps) > 80 else ""), ""]

    L += ["## Color"]
    color_props = {}
    for k, v in custom_props.items():
        looks_color = re.search(r"^#[0-9a-f]{3,8}\b|^(rgba?|hsla?|oklch|oklab|lch|lab|color-mix)\(|^var\(--[\w-]*(color|colour)", v, re.I)
        named_color = re.search(r"colou?r|bg|fg|surface|brand|accent|primary|secondary|foreground|background|border", k, re.I) \
            and not re.search(r"shadow|radius|size|space|font|leading|duration|ease", k, re.I) \
            and not re.match(r"^[\d.]+(rem|px|em|%)?$", v)
        if looks_color or named_color:
            color_props[k] = v
    if color_props:
        L.append("CSS custom properties that look like color (name: value, uses):")
        for k, v in list(color_props.items())[:40]:
            L.append(f"- `{k}: {v}` ({var_uses.get(k, 0)} uses)")
    if scss_vars:
        L.append("SCSS variables: " + ", ".join(f"`${k}: {v}`" for k, v in list(scss_vars.items())[:25]))
    L += [f"Hex colors by frequency: {top(colors, n + 8)}",
          f"Functional colors: {top(func_colors, 8)}",
          f"Tailwind color utilities: {top(tw_colors, n + 4)}",
          f"Dark mode signals: {dark}", ""]
    tw_name, tw_snip = tailwind_config(root)
    if tw_snip:
        L += [f"Tailwind theme (`{tw_name}`), first part:", "```js", tw_snip.strip(), "```", ""]

    other_props = {k: v for k, v in custom_props.items() if k not in color_props}
    if other_props:
        L.append("Other tokens (custom properties):")
        for k, v in list(other_props.items())[:40]:
            L.append(f"- `{k}: {v}` ({var_uses.get(k, 0)} uses)")
        L.append("")

    L += ["## Typography",
          f"- Web fonts loaded: {top(web_fonts, 8)}",
          f"- font-family (first family in each stack): {top(font_first, 8)}",
          f"- font-size: {top(font_sizes, n)}",
          f"- Tailwind text sizes: {top(tw_text, n)}",
          f"- font-weight: {top(weights, 8)} | Tailwind: {top(tw_weight, 8)}",
          f"- line-height: {top(line_heights, 8)}",
          f"- letter-spacing: {top(tracking, 6)}", ""]
    L += ["## Shape, depth and spacing",
          f"- border-radius: {top(radius, 8)} | Tailwind: {top(tw_round, 8)}",
          f"- box-shadow: {top(shadows, 5, '`{k}` ({v})')} | Tailwind: {top(tw_shadow, 6)}",
          f"- padding/margin/gap: {top(spacing_css, n)}",
          f"- Tailwind spacing steps: {top(tw_space, n)}", ""]
    L += ["## Layout and breakpoints",
          f"- max-width: {top(max_w, 8)} | Tailwind max-w: {top(tw_maxw, 8)}",
          f"- @media: {top(media, 10)}",
          f"- Tailwind breakpoint prefixes: {top(tw_bp, 5)}", ""]
    L += ["## Motion",
          f"- transition/animation declarations: {top(motion_decls, 8, '`{k}` ({v})')}",
          f"- durations: {top(durations, 8)}",
          f"- easings: {top(easings, 8)}",
          f"- @keyframes: {top(keyframes, 12)}",
          f"- Tailwind motion utilities: {top(tw_motion, 10)}",
          f"- JS / Dart motion: {top(motion_files, 4)}; values: {top(js_motion, 10)}",
          f"- Reduced-motion handling: {reduced} occurrences" + ("  <- none: add a fallback" if reduced == 0 else ""), ""]
    L += ["## Locale, language and money",
          f"- RTL signals: {rtl}; lang attributes: {top(langs, 6)}; locale files: {', '.join(locale_files) or 'none'}",
          f"- Locale-aware number formatting calls: {intl}",
          f"- Currency codes in markup: {top(currencies, 6)}",
          f"- Price strings as written: {top(prices, 8, '`{k}`')}", ""]
    L += ["## Accessibility signals",
          f"- Focus styles: {focus_styles}; outline removed: {outline_none}"
          + ("  <- check every removed outline has a replacement" if outline_none and outline_none >= focus_styles else ""),
          f"- Images: {imgs}, with alt: {imgs_alt}; aria attributes: {aria}; screen-reader-only text: {sr_only}",
          f"- Form labels: {labels} for {inputs} inputs", ""]
    L += ["## Brand assets",
          ", ".join(f"`{b}`" for b in brand[:15]) or "no logo or favicon files found",
          f"PWA manifest: {', '.join(manifest) or 'none'}; theme-color: {', '.join(theme_color) or 'none'}", ""]

    L += ["## Copy samples (voice and labels)"]
    any_copy = False
    for role in ("home", "login", "signup", "store / catalog", "product detail", "cart", "checkout", "account"):
        for r in pages.get(role, [])[:2] + comps.get(role, [])[:1]:
            p = os.path.join(root, r)
            samples = extract_text_samples(texts.get(p, ""))
            if samples:
                any_copy = True
                L.append(f"- `{r}`: " + " | ".join(samples))
    if not any_copy:
        L.append("No literal headings or button labels found (copy may come from a CMS or translation files).")
    L.append("")
    return "\n".join(L)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", help="project root folder")
    ap.add_argument("--out", help="write the report here instead of stdout")
    ap.add_argument("--top", type=int, default=12, help="how many values to list per category")
    args = ap.parse_args()
    if not os.path.isdir(args.project):
        sys.exit(f"Not a folder: {args.project}")
    report = scan(args.project, args.top)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(report)
        print(f"Wrote {args.out} ({len(report.splitlines())} lines)")
    else:
        print(report)


if __name__ == "__main__":
    main()
