"""Downloads Google Fonts as woff2 (latin and latin-ext subsets, for accented characters) into a folder, and writes fonts.css.

HyperFrames renders offline: each shot copies the @font-face rules from fonts.css with assets/fonts/... paths.
Usage: python -I polices_locales.py assets/fonts ["Montserrat:600,700,800" "Inter:400,500,600,700" "JetBrains Mono:400,500"]
"""
import os, re, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
out = sys.argv[1]
specs = sys.argv[2:] or ["Montserrat:600,700,800", "Inter:400,500,600,700", "JetBrains Mono:400,500"]
os.makedirs(out, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
css_out = []; n = 0
for spec in specs:
    fam, ws = spec.split(":")
    url = "https://fonts.googleapis.com/css2?family=" + fam.replace(" ", "+") + ":wght@" + ";".join(ws.split(",")) + "&display=swap"
    css = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read().decode()
    for sub, body in re.findall(r"/\* ([a-z-]+) \*/\s*@font-face \{(.*?)\}", css, re.S):
        if sub not in ("latin", "latin-ext"): continue
        w = re.search(r"font-weight: (\d+)", body).group(1)
        src = re.search(r"url\((https://[^)]+\.woff2)\)", body).group(1)
        rng = re.search(r"unicode-range: ([^;]+);", body)
        fn = f"{fam.replace(' ', '')}-{w}{'' if sub == 'latin' else '-ext'}.woff2"
        open(os.path.join(out, fn), "wb").write(urllib.request.urlopen(src, timeout=60).read()); n += 1
        css_out.append(f"@font-face {{ font-family: '{fam}'; font-weight: {w}; font-style: normal; src: url('assets/fonts/{fn}') format('woff2');"
                       + (f" unicode-range: {rng.group(1)};" if rng else "") + " }")
open(os.path.join(out, "fonts.css"), "w", encoding="utf-8").write("\n".join(css_out) + "\n")
print(n, "woff2 files →", out)
