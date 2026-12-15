#!/usr/bin/env python3
"""实测音频/视频文件时长（写时间轴前必跑，禁止估算）。

用法: python3 media_probe.py <文件或 glob 模式...>
示例: python3 media_probe.py vo_shot*.mp3 out/final.mp4
"""
import glob
import sys


def probe(path):
    if path.lower().endswith(".mp3"):
        from mutagen.mp3 import MP3

        return MP3(path).info.length, "mp3"
    from mutagen.mp4 import MP4

    info = MP4(path).info
    codec = getattr(info, "codec", "n/a")
    return info.length, f"mp4 audio={codec}"


def main():
    try:
        import mutagen  # noqa: F401
    except ImportError:
        sys.exit("缺少 mutagen，请先运行: python3 -m pip install mutagen")

    files = []
    for arg in sys.argv[1:]:
        files.extend(sorted(glob.glob(arg)) or [arg])
    if not files:
        sys.exit(__doc__)

    total = 0.0
    for f in files:
        try:
            dur, kind = probe(f)
        except Exception as exc:
            print(f"{f}: 读取失败 ({exc})")
            continue
        total += dur
        print(f"{f}: {dur:.1f}s  [{kind}]")
    print(f"TOTAL: {total:.1f}s = {total / 60:.2f} min")


if __name__ == "__main__":
    main()
