# comfy_qwen_layer.py — submit one Qwen-Image-2512 layer to local ComfyUI and fetch the result.
#
# Usage:
#   python comfy_qwen_layer.py --prompt "scene description" --out-dir <dir> --out-name background
#       [--width 1664] [--height 928] [--seed N] [--isolated] [--steps 50]
#       (seed omitted = random; --isolated prepends the element isolation clause)
#
# The style suffix and Chinese negative prompt below are shared by ALL layers of ALL
# shots. Only the scene description changes. Requires ComfyUI at 127.0.0.1:8188 started
# with --disable-pinned-memory, the ComfyUI-GGUF node pack, and the three Qwen-Image-2512
# model files listed in references/local-comfyui-pipeline.md.
import argparse
import json
import os
import random
import time
import urllib.request

SERVER = "http://127.0.0.1:8188"

UNET = "qwen-image-2512-Q4_K_M.gguf"
CLIP = "qwen_2.5_vl_7b_fp8_scaled.safetensors"
VAE = "qwen_image_vae.safetensors"

DEFAULT_LORA = "Qwen-Image-2512-Lightning-8steps-V1.0-bf16.safetensors"
# lightx2v Lightning distillation LoRA recommendation: 4-8 steps, cfg 1.0
LIGHTNING_STEPS = 8
LIGHTNING_CFG = 1.0

STYLE_POSITIVE = (
    "editorial paper collage infographic, archival documentary style: strict grid "
    "modular layout, vintage kraft paper texture, halftone Ben-Day dots, limited "
    "palette of mustard yellow, brick red, dark teal, black and parchment beige, "
    "ripped paper edges, flat graphic design, no gradients"
)
STYLE_NEGATIVE = (
    "低分辨率，低画质，肢体畸形，手指畸形，画面过饱和，蜡像感，人脸无细节，"
    "过度光滑，画面具有AI感。构图混乱。文字模糊，扭曲"
)

# Isolation clause for element layers (environment/character/props) that will be
# cut out with SAM and composited via shot_layout.json. Enabled with --isolated.
ISOLATION_CLAUSE = (
    "isolated single subject centered on plain parchment beige paper background, "
    "generous empty margin, "
)


def build_prompt(scene, width, height, seed, steps, prefix, cfg=4.0, lora_name=None, lora_strength=1.0):
    model_source = ["11", 0]
    nodes = {}
    if lora_name:
        nodes["20"] = {"class_type": "LoraLoaderModelOnly",
                       "inputs": {"lora_name": lora_name, "strength_model": lora_strength,
                                  "model": ["11", 0]}}
        model_source = ["20", 0]
    nodes.update({
        "3": {"class_type": "KSampler",
              "inputs": {"seed": seed, "steps": steps, "cfg": cfg,
                         "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0,
                         "model": ["12", 0], "positive": ["6", 0],
                         "negative": ["8", 0], "latent_image": ["5", 0]}},
        "5": {"class_type": "EmptySD3LatentImage",
              "inputs": {"width": width, "height": height, "batch_size": 1}},
        "6": {"class_type": "CLIPTextEncode",
              "inputs": {"clip": ["10", 0], "text": scene + ", " + STYLE_POSITIVE}},
        "8": {"class_type": "CLIPTextEncode",
              "inputs": {"clip": ["10", 0], "text": STYLE_NEGATIVE}},
        "10": {"class_type": "CLIPLoader",
               "inputs": {"clip_name": CLIP, "type": "qwen_image", "device": "default"}},
        "11": {"class_type": "UnetLoaderGGUF",
               "inputs": {"unet_name": UNET}},
        "12": {"class_type": "ModelSamplingAuraFlow",
               "inputs": {"shift": 3.1, "model": model_source}},
        "13": {"class_type": "VAELoader",
               "inputs": {"vae_name": VAE}},
        "14": {"class_type": "VAEDecode",
               "inputs": {"samples": ["3", 0], "vae": ["13", 0]}},
        "15": {"class_type": "SaveImage",
               "inputs": {"images": ["14", 0], "filename_prefix": prefix}},
    })
    return nodes


def post_json(path, payload):
    req = urllib.request.Request(
        SERVER + path, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def get_json(path):
    with urllib.request.urlopen(SERVER + path, timeout=30) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True, help="scene description (style is appended automatically)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--out-name", required=True, help="output file name without extension")
    ap.add_argument("--width", type=int, default=1664)
    ap.add_argument("--height", type=int, default=928)
    ap.add_argument("--seed", type=int, default=None, help="omit for random")
    ap.add_argument("--steps", type=int, default=None,
                    help="default 50; with --lightning defaults to 8")
    ap.add_argument("--cfg", type=float, default=None,
                    help="default 4.0; with --lightning defaults to 1.0")
    ap.add_argument("--lightning", action="store_true",
                    help="load lightx2v Lightning LoRA for 4-8 step generation")
    ap.add_argument("--lora-name", default=DEFAULT_LORA)
    ap.add_argument("--lora-strength", type=float, default=1.0)
    ap.add_argument("--isolated", action="store_true",
                    help="element layer: single subject on plain background for SAM cutout")
    ap.add_argument("--timeout", type=int, default=1800)
    args = ap.parse_args()

    scene = (ISOLATION_CLAUSE + args.prompt) if args.isolated else args.prompt
    seed = args.seed if args.seed is not None else random.randint(0, 2**62)
    steps = args.steps if args.steps is not None else (LIGHTNING_STEPS if args.lightning else 50)
    cfg = args.cfg if args.cfg is not None else (LIGHTNING_CFG if args.lightning else 4.0)
    lora_name = args.lora_name if args.lightning else None
    os.makedirs(args.out_dir, exist_ok=True)
    tmp_prefix = "comfy_qwen_layer_tmp"

    resp = post_json("/prompt", {"prompt": build_prompt(scene, args.width, args.height, seed, steps, tmp_prefix, cfg, lora_name, args.lora_strength)})
    pid = resp["prompt_id"]
    print(f"queued prompt_id={pid} seed={seed} steps={steps} cfg={cfg} lora={lora_name or 'none'}")

    deadline = time.time() + args.timeout
    entry = None
    while time.time() < deadline:
        time.sleep(2)
        hist = get_json(f"/history/{pid}")
        if pid in hist and hist[pid].get("status", {}).get("completed"):
            entry = hist[pid]
            break
        if pid in hist and hist[pid].get("status", {}).get("status_str") == "error":
            raise SystemExit("generation failed: " + json.dumps(hist[pid]["status"])[:800])
    if entry is None:
        raise SystemExit("timeout waiting for generation")

    imgs = entry["outputs"]["15"]["images"]
    if not imgs:
        raise SystemExit("no images in history outputs")
    info = imgs[0]
    url = f"{SERVER}/view?filename={info['filename']}&subfolder={info.get('subfolder','')}&type={info.get('type','output')}"
    out_path = os.path.join(args.out_dir, args.out_name + ".png")
    with urllib.request.urlopen(url, timeout=60) as r, open(out_path, "wb") as f:
        f.write(r.read())
    print(f"saved {out_path}  (seed={seed})")


if __name__ == "__main__":
    main()
