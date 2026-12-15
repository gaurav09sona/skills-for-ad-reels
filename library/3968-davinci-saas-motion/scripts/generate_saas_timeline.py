#!/usr/bin/env python3
"""Generate a 60 fps FCP7 XML timeline for DaVinci Resolve SaaS ads."""
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path

SCENES = [
    ("Scene 1 - Hook & Hero Text", 0.15),
    ("Scene 2 - Problem UI Card", 0.18),
    ("Scene 3 - 3D Feature Showcase", 0.22),
    ("Scene 4 - Workflow & Icons", 0.18),
    ("Scene 5 - Social Proof & Metrics", 0.14),
    ("Scene 6 - CTA & Logo Lockup", 0.13),
]


def build_fcp7_xml(duration_sec: float, fps: int = 60, width: int = 1920, height: int = 1080) -> str:
    total_frames = int(round(duration_sec * fps))
    xmeml = ET.Element("xmeml", version="4")
    seq = ET.SubElement(xmeml, "sequence", id="saas-ad-60fps")
    ET.SubElement(seq, "name").text = "SaaS_Ad_60fps"
    ET.SubElement(seq, "duration").text = str(total_frames)

    rate = ET.SubElement(seq, "rate")
    ET.SubElement(rate, "timebase").text = str(fps)
    ET.SubElement(rate, "ntsc").text = "FALSE"

    media = ET.SubElement(seq, "media")
    video = ET.SubElement(media, "video")
    fmt = ET.SubElement(video, "format")
    sc = ET.SubElement(fmt, "samplecharacteristics")
    ET.SubElement(sc, "width").text = str(width)
    ET.SubElement(sc, "height").text = str(height)
    ET.SubElement(sc, "pixelaspectratio").text = "square"

    track = ET.SubElement(video, "track")
    cursor = 0
    for idx, (name, frac) in enumerate(SCENES, 1):
        dur = total_frames - cursor if idx == len(SCENES) else int(round(total_frames * frac))
        clip = ET.SubElement(track, "clipitem", id=f"scene-{idx}")
        ET.SubElement(clip, "name").text = name
        ET.SubElement(clip, "duration").text = str(dur)
        ET.SubElement(clip, "start").text = str(cursor)
        ET.SubElement(clip, "end").text = str(cursor + dur)
        ET.SubElement(clip, "in").text = "0"
        ET.SubElement(clip, "out").text = str(dur)
        cursor += dur

    ET.indent(xmeml, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(xmeml, encoding="unicode")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 60fps FCP7 XML for DaVinci Resolve SaaS ads.")
    parser.add_argument("--output", default="saas_ad_60fps.xml", help="Output XML file path")
    parser.add_argument("--duration", type=float, default=30.0, help="Total ad duration in seconds")
    args = parser.parse_args()

    out_path = Path(args.output)
    out_path.write_text(build_fcp7_xml(args.duration), encoding="utf-8")
    print(f"Generated {out_path} ({args.duration}s @ 60fps)")


if __name__ == "__main__":
    main()
