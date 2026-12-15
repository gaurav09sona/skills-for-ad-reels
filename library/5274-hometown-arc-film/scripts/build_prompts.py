#!/usr/bin/env python3
"""Turn a scene bank into ready-to-paste Flow prompts (image + motion) and a review sheet.

Each scene in scene-bank.json may either carry finished `image_prompt` / `motion_prompt`
strings, or the raw fields below, from which the prompts are assembled with the house style:
  subject, material, background, light, motion
Writes: <project>/prompts/flow_image_prompts.json, flow_motion_prompts.json, prompts.md
"""
import argparse, json
from pathlib import Path

IMAGE_TAIL = (
    "One original full-bleed 16:9 landscape photographic first frame. One monumental broad shallow CONVEX curved edge, "
    "with its highest apex near x50%, y54% and both sides descending toward y68-72%. Material fills the lower area and "
    "continues beyond the left, right and bottom edges. The upper 40-50% is quiet, uninterrupted negative space. Use a very "
    "close low/tangent view or appropriate cropped macro/telephoto view, not a complete little object centered in the frame. "
    "Award-winning editorial macro photography shot on a high-resolution medium-format camera: tack-sharp, crisp micro-detail "
    "where the material is, credible real-world material microstructure, controlled grazing light, rich but natural colour "
    "with a slightly warm photographic print tone, extremely fine subtle film grain only. Clean separation between material "
    "and the upper field. Not CGI, not illustration, no neon, no painting filter, no haze over the subject. Absolutely no text, "
    "letters, captions, logos, watermarks, borders or frames anywhere in the image. Additional exclusions: no people's faces; "
    "no tourist postcard of a whole landmark; no blur, no low resolution, everything in razor-sharp macro focus where the material is."
)
MOTION_TAIL = (
    " Locked-off camera on a tripod with an extremely slow, smooth push-in. The broad curved edge and the composition stay "
    "exactly as in the first frame; the upper background stays clean, calm and empty. Photorealistic high-end commercial macro "
    "cinematography, natural physics, crisp detail, no new objects, no people, no text, no logos, no cuts, no transitions, no morphing."
)

def image_prompt(r):
    if r.get('image_prompt'): return r['image_prompt']
    return (f"Subject: {r['subject']}. {r.get('material','')} Upper background: {r['background']}. "
            f"Light: {r['light']}. " + IMAGE_TAIL)

def motion_prompt(r):
    m = r.get('motion_prompt') or r['motion']
    return m if 'Locked-off camera' in m else m.rstrip('. ') + '.' + MOTION_TAIL

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', type=Path, required=True)
    a = ap.parse_args()
    bank = json.loads((a.project/'scene-bank.json').read_text(encoding='utf-8'))
    rows = bank['scenes']
    assert len(rows) == 37, f'need 37 scenes, got {len(rows)}'
    out = a.project/'prompts'; out.mkdir(exist_ok=True)
    imgs = [{'scene_id': r['scene_id'], 'label': r.get('label', ''), 'prompt': image_prompt(r)} for r in rows]
    mots = [{'scene_id': r['scene_id'], 'label': r.get('label', ''), 'seconds': r.get('clip_seconds', 8 if r['scene_id'] == 'scene01' else 3),
             'prompt': motion_prompt(r)} for r in rows]
    (out/'flow_image_prompts.json').write_text(json.dumps(imgs, ensure_ascii=False, indent=1), encoding='utf-8')
    (out/'flow_motion_prompts.json').write_text(json.dumps(mots, ensure_ascii=False, indent=1), encoding='utf-8')
    md = [f"# {bank.get('title','')} · Flow 提示词\n"]
    for i, m in zip(imgs, mots):
        md.append(f"## {i['scene_id']} {i['label']}\n\n**图（Nano Banana 3 · 2K · 16:9）**\n\n{i['prompt']}\n\n"
                  f"**动（Omni · 帧模式 · {m['seconds']} 秒）**\n\n{m['prompt']}\n")
    (out/'prompts.md').write_text('\n'.join(md), encoding='utf-8')
    print(f'wrote {out}/prompts.md and JSON for {len(rows)} scenes')

if __name__ == '__main__':
    main()
