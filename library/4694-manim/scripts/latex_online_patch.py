"""
latex_online_patch.py - Zero-dependency cloud LaTeX compilation for Manim.
Intercepts Manim's tex_to_svg_file to compile LaTeX formulas via QuickLaTeX
and dvisvgm server-side, with local disk caching in media/Tex.
"""

import os
import urllib.parse
from pathlib import Path
import requests
from manim import config
from manim.utils.tex_file_writing import generate_tex_file
import manim.mobject.text.tex_mobject


def enable_quicklatex():
    """Patches Manim globally to render MathTex and Tex without local TeX Live."""
    def quicklatex_tex_to_svg(expression, environment=None, tex_template=None):
        if tex_template is None:
            tex_template = config["tex_template"]
        tex_file = Path(generate_tex_file(expression, environment, tex_template))
        svgfilepath = tex_file.with_suffix(".svg")
        
        # Check local cache first
        if svgfilepath.exists():
            return str(svgfilepath)
        
        formula = f"\\begin{{{environment}}}\n{expression}\n\\end{{{environment}}}" if environment else expression
        params = {
            "formula": formula,
            "preamble": r"\usepackage{amsmath}\usepackage{amssymb}\usepackage{amsfonts}",
            "out": 2,  # Raw SVG output
        }
        payload = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        resp = requests.post("https://www.quicklatex.com/latex3.f", data=payload, timeout=20)
        if not resp.text.startswith("0"):
            raise RuntimeError(f"QuickLaTeX compilation failed for '{expression}': {resp.text}")
        
        svgurl = resp.text.split("\n")[-1].split(" ")[0].replace("png", "svg")
        svgtext = requests.get(svgurl, headers={"Accept-Encoding": "identity"}, timeout=20).text
        svgfilepath.write_text(svgtext, encoding="utf-8")
        return str(svgfilepath)

    manim.mobject.text.tex_mobject.tex_to_svg_file = quicklatex_tex_to_svg

