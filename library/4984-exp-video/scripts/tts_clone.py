#!/usr/bin/env python3
"""专用口播 TTS —— 本地 IndexTTS-2 零样本克隆（已替换原 Kimi 网关/MiniMax 方案）。

用法:
  单段:  python3 tts_clone.py --text "口播文案" --output out.mp3
  批量:  python3 tts_clone.py --segments segments.json --out-dir outdir/
         segments.json 格式: [{"name": "vo_s1", "text": "..."}, ...]

音色: 默认取脚本同级 ../assets/spk_prompt.wav（用户认可的参考音色样本，
从 dram-memory-crisis 参考音频剪出的 18s 纯净语音）。可用 --reference 更换。

运行环境（重要）:
  本脚本必须用 IndexTTS-2 仓库的 venv 解释器运行:
    C:\\Users\\mfker\\Desktop\\githubs\\index-tts\\.venv\\Scripts\\python.exe
  仓库位置可用环境变量 INDEXTTS_REPO 覆盖。

输出: 内部生成 22050 Hz 单声道 WAV；--output 以 .mp3 结尾时自动转码
（借用 index-tts venv 内 imageio-ffmpeg 的 ffmpeg + libmp3lame）。

失败纪律: 本地推理失败直接报错退出，无供应商回退（规则见
references/tts-rules.md 第 3 条）；失败块用同一音色重跑。
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_REPO = Path(r"C:\Users\mfker\Desktop\githubs\index-tts")
FFMPEG_REL = Path(".venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe")


def _default_reference() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "spk_prompt.wav"


def _repo() -> Path:
    return Path(os.environ.get("INDEXTTS_REPO", str(DEFAULT_REPO)))


def _load_engine(use_fp16: bool):
    repo = _repo()
    if not (repo / "checkpoints/config.yaml").exists():
        raise SystemExit(f"IndexTTS-2 仓库或权重缺失: {repo}（可用 INDEXTTS_REPO 指定）")
    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    os.chdir(repo)
    sys.path.insert(0, str(repo))
    try:
        from indextts.infer_v2 import IndexTTS2
    except ImportError as exc:
        raise SystemExit(
            "无法导入 indextts——请用 index-tts 仓库的 venv 解释器运行本脚本:\n"
            f"  {repo / '.venv/Scripts/python.exe'}\n({exc})"
        )
    return IndexTTS2(cfg_path="checkpoints/config.yaml", model_dir="checkpoints", use_fp16=use_fp16)


def _to_mp3(wav: Path, mp3: Path) -> None:
    ffmpeg = _repo() / FFMPEG_REL
    if not ffmpeg.exists():
        raise SystemExit(f"找不到 ffmpeg: {ffmpeg}")
    subprocess.run(
        [str(ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
         "-i", str(wav), "-codec:a", "libmp3lame", "-q:a", "4", str(mp3)],
        check=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text")
    ap.add_argument("--output")
    ap.add_argument("--segments", help="批量 JSON 文件")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--reference", default=str(_default_reference()))
    ap.add_argument("--fp32", action="store_true", help="禁用 fp16（默认开启，省显存）")
    args = ap.parse_args()

    ref = Path(args.reference)
    if not ref.exists():
        raise SystemExit(f"参考音色不存在: {ref}")

    jobs = []
    if args.segments:
        for item in json.loads(Path(args.segments).read_text(encoding="utf-8")):
            jobs.append((item["text"], Path(args.out_dir) / f"{item['name']}.mp3"))
    elif args.text and args.output:
        jobs.append((args.text, Path(args.output)))
    else:
        ap.error("需要 --text+--output 或 --segments")

    tts = _load_engine(use_fp16=not args.fp32)
    for text, out in jobs:
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.suffix.lower() == ".mp3":
            with tempfile.TemporaryDirectory() as td:
                tmp_wav = Path(td) / "out.wav"
                tts.infer(spk_audio_prompt=str(ref), text=text, output_path=str(tmp_wav))
                _to_mp3(tmp_wav, out)
        else:
            tts.infer(spk_audio_prompt=str(ref), text=text, output_path=str(out))
        print(f"[clone] saved: {out}")


if __name__ == "__main__":
    main()
