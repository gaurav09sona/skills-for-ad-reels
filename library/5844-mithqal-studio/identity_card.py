#!/usr/bin/env python3
"""Mithqal Studio — the identity card (one still, 1080×1920).
usage: identity_card.py mithqal-identity.json card/   → then: bash finish.sh still card 0.3 identity_card.png"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rig import character, defs as rig_defs
from worlds import world, GY

ID = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
os.makedirs(out, exist_ok=True)
MSH = os.environ.get("MS_HOME", "")
if MSH and not os.path.exists(os.path.join(out, "assets")):
    import shutil; shutil.copytree(os.path.join(MSH, "assets"), os.path.join(out, "assets"))
P, FONT = ID["palette"], ID["fonts"]; INK, ACC, HI, B = P["ink"], P["accent"], P["highlight"], P["blocks"]
W = world(ID)
def darker(h, k=.78):
    h = h.lstrip("#"); return "#%02x%02x%02x" % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))
hero = character("h", ID, 300, GY, 1.3)
if not hero:   # no characters → a symbol of light
    hero = f'<g transform="translate(300 {GY - 300})"><circle r="120" fill="#fff6c8" opacity=".8"/><circle r="50" fill="{HI}" stroke="{INK}" stroke-width="4"/></g>'
sw = "".join(f'<span class="sw" style="background:{c}"></span>' for c in B)
types = "".join(f'<span class="tp" style="background:{c}">{t}</span>' for t, c in ID.get("type_colors", {}).items())
html = f'''<!doctype html><html lang="ar"><head><meta charset="UTF-8"/><link rel="stylesheet" href="assets/fonts.css"/><script src="assets/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }} html,body {{ width:1080px; height:1920px; overflow:hidden; }}
#root {{ position:absolute; inset:0; overflow:hidden; }} .layer {{ position:absolute; inset:0; width:1080px; height:1920px; }}
.abs {{ position:absolute; }}
#name {{ left:0; right:0; top:110px; text-align:center; direction:rtl; font:{FONT.get("hook_weight", 700)} 118px/1.25 "{FONT["title"]}", serif; color:#fff;
  -webkit-text-stroke:5px {INK}; paint-order:stroke fill; text-shadow:0 10px 0 {INK}; }}
#handle {{ left:0; right:0; top:285px; text-align:center; font:700 40px/1.3 "{FONT["small"]}", sans-serif; color:{"#ffffff" if ID.get("feeling") == "night" else INK}; direction:ltr; }}
#hook {{ left:0; right:0; top:390px; text-align:center; direction:rtl; }}
#hook .h1 {{ font:{FONT.get("hook_weight", 700)} 70px/1.35 "{FONT["hook"]}", sans-serif; color:#fff; -webkit-text-stroke:4px {INK}; paint-order:stroke fill; text-shadow:0 8px 0 {INK}; white-space:nowrap; }}
#hook .h1 b {{ color:{HI}; font-weight:inherit; }}
#hook .h2 {{ display:inline-block; margin-top:12px; padding:8px 36px; border:3px solid {INK}; border-radius:999px; background:{ACC}; font:800 38px/1.3 "{FONT["small"]}", sans-serif; color:#fff; box-shadow:0 6px 0 {INK}; }}
#panel {{ left:560px; top:560px; width:470px; padding:26px 28px; background:rgba(255,255,255,.95); border:4px solid {INK}; border-radius:36px; box-shadow:0 10px 0 {INK}40; direction:rtl; }}
.lab {{ font:700 30px/1.3 "{FONT["small"]}", sans-serif; color:{darker(INK, 1)}; opacity:.7; margin:6px 0 8px; }}
.sw {{ display:inline-block; width:56px; height:56px; margin-left:8px; border-radius:50%; border:4px solid {INK}; }}
.pair span {{ display:inline-block; padding:6px 22px; margin-left:10px; border:3px solid {INK}; border-radius:999px; font:800 28px/1.3 "{FONT["small"]}", sans-serif; }}
.f1 {{ font:{FONT.get("hook_weight", 700)} 58px/1.3 "{FONT["hook"]}", sans-serif; color:{INK}; }}
.f2 {{ font:800 40px/1.4 "{FONT["caption"]}", sans-serif; color:{INK}; }}
.f3 {{ font:700 40px/1.5 "Amiri", serif; color:{INK}; }}
#plate {{ left:36px; right:36px; top:1150px; height:236px; border-radius:36px; background:rgba(255,255,255,.94); border:3px solid {INK}; display:flex; flex-direction:column; justify-content:center; text-align:center; }}
#plate .ar {{ direction:rtl; font:800 48px/1.36 "{FONT["caption"]}", sans-serif; color:{INK}; }} #plate .ar b {{ color:{darker(HI, .8)}; }}
#plate .en {{ font:600 26px/1.3 "{FONT["caption"]}", "Cairo", sans-serif; color:{INK}; opacity:.7; margin-top:6px; }}
#types {{ left:0; right:0; top:1470px; text-align:center; direction:rtl; }}
.tp {{ display:inline-block; margin:8px; padding:8px 30px; border:3px solid {INK}; border-radius:999px; font:700 36px/1.3 "{FONT["small"]}", sans-serif; color:{INK}; box-shadow:0 5px 0 {INK}; }}
#foot {{ left:0; right:0; top:1800px; text-align:center; font:700 28px/1.3 "{FONT["small"]}", sans-serif; color:{"#ffffff" if ID.get("feeling") == "night" else INK}; opacity:.55; direction:rtl; }}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="1080" data-height="1920">
 <svg class="layer" viewBox="0 0 1080 1920" overflow="visible"><defs>{rig_defs(ID)}{W["sky"]}</defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#sky)"/><g>{W["far"]}</g>
  <g transform="translate(0 -70)">{W["mid"]}{hero}</g></svg>
 <div id="name" class="abs">{ID["name_ar"]}</div>
 <div id="handle" class="abs">{ID.get("name_en", "")}  ·  {ID.get("handle", "")}</div>
 <div id="hook" class="abs"><div class="h1">عنوان <b>الحلقة</b> هنا</div><div class="h2">ابعتها لحد محتاجها</div></div>
 <div id="panel" class="abs"><div class="lab">الألوان</div><div>{sw}</div>
   <div class="pair" style="margin-top:14px"><span style="background:{ACC};color:#fff">الكبسولة</span><span style="background:{HI}">الكلمة المهمة</span></div>
   <div class="lab" style="margin-top:18px">الخطوط</div><div class="f1">عنوانٌ جميل</div><div style="font:700 24px Tajawal,sans-serif;opacity:.6;direction:ltr;text-align:right">{FONT["hook"]}</div><div class="f2">كلام الشيخ — {FONT["caption"]}</div>
   <div class="f3">﴿ٱللَّهُ نُورُ ٱلسَّمَٰوَٰتِ﴾</div></div>
 <div id="plate" class="abs"><div class="ar">وأعظمُ نعمِ اللهِ عليك… <b>ما هو؟</b></div>{'<div class="en">And the greatest of Allah&#39;s blessings upon you… what is it?</div>' if ID.get("captions", {}).get("english", True) else ''}</div>
 <div id="types" class="abs">{types}</div>
 <div id="foot" class="abs">هوية {ID["name_ar"]} · Mithqal Studio</div>
</div>
<script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }}); tl.set({{}}, {{}}, 1); window.__timelines["main"] = tl;</script>
</body></html>'''
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
print("ok →", out)
