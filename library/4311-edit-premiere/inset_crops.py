#!/usr/bin/env python3
"""
inset_crops.py — vision-guided crop offsets for the INSET (S3) style's b-roll.

  python3 inset_crops.py BROLL_DIR [N_OPTS=3]     (needs ANTHROPIC_API_KEY; INSET_CROP_MAX env, default 3)

In the inset style the b-roll sits in a fixed ~880x495 (16:9) box in FRONT of the full-screen talking
head, cover-cropped to fill the box — a blind center crop can slice off the subject. For each beat's
inset b-roll candidates (the cover-croppable photos; logos/news-cards are 'contain' and need no crop),
this LOOKS at the proposed crop with the vision model and pans it until nothing important is cut, up to
INSET_CROP_MAX looks. Always cover (the box stays full) — pan only, no letterbox.

Writes broll/inset_crops.json  {<path-relative-to-BROLL_DIR>: {off_x, off_y, iters, reason}}  which
place_styles.py reads (-> cover_filters off/off_x). Degrades gracefully: no ANTHROPIC_API_KEY or no
Pillow -> writes {} and exits 0 (the build then uses the default center crop).
"""
import sys, os, json, base64, io
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import styles as S
from place_styles import _candidates

MODEL = "claude-opus-4-8"
SLOT = S.S3_BR_SLOT                                  # (x, y, 880, 495) inset box
PREVIEW_W, PREVIEW_H = SLOT[2], SLOT[3]

SYS = """You frame a b-roll image for a small INSET box (16:9) shown IN FRONT of a talking head in a
vertical reel. The box always shows a cover-crop of the image (it is fully filled; anything outside the
crop is not shown). Pan the crop so nothing IMPORTANT is cut off — a face, the main subject/product, a
logo, or readable text must stay fully inside the box. You are shown (1) the FULL source image and
(2) the CURRENT crop the box will show. If the current crop already keeps everything important, set
ok=true. Otherwise set ok=false and return the ideal crop CENTER as off_x and off_y in [0,1]
(0.5,0.5 = image center; SMALLER off_x shows more of the LEFT, smaller off_y shows more of the TOP). The
box is always full — you can only pan, never zoom out."""

SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "ok": {"type": "boolean", "description": "true if the current crop keeps everything important"},
        "off_x": {"type": "number", "description": "ideal horizontal crop center, 0..1"},
        "off_y": {"type": "number", "description": "ideal vertical crop center, 0..1"},
        "reason": {"type": "string", "description": "a few words: what was cut, or why it's fine"},
    }, "required": ["ok", "off_x", "off_y", "reason"],
}


def _fit(size, m):
    w, h = size
    if max(w, h) <= m:
        return size
    s = m / float(max(w, h))
    return (max(1, round(w * s)), max(1, round(h * s)))


def _b64_png(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.standard_b64encode(buf.getvalue()).decode()


def _preview(im, off_x, off_y):
    box = S.cover_source_box(im.width, im.height, SLOT, off_x, off_y)
    return im.crop(box).resize((PREVIEW_W, PREVIEW_H))


def refine(client, Image, path, beat_text, max_looks):
    """Pan the cover-crop until the model is satisfied (or max_looks). Returns (off_x, off_y, iters, reason)."""
    im = Image.open(path).convert("RGB")
    full_b64 = _b64_png(im.resize(_fit(im.size, 1024)))
    off_x, off_y, reason = 0.5, 0.5, "center"
    for look in range(1, max_looks + 1):
        prev_b64 = _b64_png(_preview(im, off_x, off_y))
        try:
            msg = client.messages.create(
                model=MODEL, max_tokens=700, thinking={"type": "adaptive"}, system=SYS,
                output_config={"format": {"type": "json_schema", "schema": SCHEMA}},
                messages=[{"role": "user", "content": [
                    {"type": "text", "text": f'Creator says: "{beat_text}".  (1) FULL source image:'},
                    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": full_b64}},
                    {"type": "text", "text": "(2) CURRENT inset crop (exactly what the box shows):"},
                    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": prev_b64}},
                    {"type": "text", "text": "Is anything important cut off? If so, return the ideal off_x/off_y."}]}])
            if msg.stop_reason == "refusal":
                return off_x, off_y, look, "refusal"
            r = json.loads("".join(b.text for b in msg.content if b.type == "text"))
        except Exception as e:
            return off_x, off_y, look, f"error:{type(e).__name__}"
        reason = (r.get("reason") or "").strip()
        if r.get("ok"):
            return off_x, off_y, look, reason or "ok"
        nx = min(1.0, max(0.0, float(r.get("off_x", off_x))))
        ny = min(1.0, max(0.0, float(r.get("off_y", off_y))))
        if abs(nx - off_x) < 0.01 and abs(ny - off_y) < 0.01:   # nothing actually moved -> done
            return nx, ny, look, reason or "stable"
        off_x, off_y = nx, ny
    return off_x, off_y, max_looks, reason or "max-looks"


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    broll_dir = sys.argv[1].rstrip("/")
    n_opts = int(sys.argv[2]) if len(sys.argv) > 2 else int(os.environ.get("STYLE_OPTS", "3"))
    max_looks = int(os.environ.get("INSET_CROP_MAX", "3"))
    out_path = os.path.join(broll_dir, "inset_crops.json")
    plan_path = os.path.join(broll_dir, "broll_plan.json")

    def write(d, msg):
        tmp = out_path + ".tmp"
        json.dump(d, open(tmp, "w"), indent=1)
        os.replace(tmp, out_path)
        print(msg)

    if not os.path.isfile(plan_path):
        print("no broll_plan.json; nothing to do"); return
    try:
        from PIL import Image
    except Exception:
        return write({}, "Pillow not available -> wrote empty inset_crops.json (build uses center crop)")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return write({}, "no ANTHROPIC_API_KEY -> wrote empty inset_crops.json (build uses center crop)")
    import anthropic
    client = anthropic.Anthropic()

    beats = json.load(open(plan_path))["beats"]
    crops, seen, n_adj = {}, set(), 0
    for bt in beats:
        for kind, path, fit in _candidates(bt, broll_dir)[:n_opts]:
            if fit != "cover":                       # logos / news-cards are contain -> no crop needed
                continue
            rel = os.path.relpath(path, broll_dir)
            if rel in seen:
                continue
            seen.add(rel)
            try:
                ox, oy, it, why = refine(client, Image, path, bt.get("text", ""), max_looks)
            except Exception as e:
                ox, oy, it, why = 0.5, 0.5, 0, f"open-error:{type(e).__name__}"
            crops[rel] = {"off_x": round(ox, 3), "off_y": round(oy, 3), "iters": it, "reason": why}
            moved = abs(ox - 0.5) > 0.01 or abs(oy - 0.5) > 0.01
            n_adj += 1 if moved else 0
            print(f"  beat{bt['i']:2} {rel}: off=({ox:.2f},{oy:.2f}) looks={it} "
                  f"{'ADJUSTED' if moved else 'center'}  — {why[:60]}")
    write(crops, f"wrote {out_path}: {len(crops)} inset images, {n_adj} repositioned")


if __name__ == "__main__":
    main()
