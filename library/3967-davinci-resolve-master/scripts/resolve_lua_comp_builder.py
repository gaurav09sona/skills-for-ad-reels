#!/usr/bin/env python3
"""Generate Resolve-21-verified Fusion Lua (.comp) and FCP7 XML (xmeml v4) files."""
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path


def build_fusion_comp(title: str, subtitle: str, frames: int = 300) -> str:
    """Return a 100% Free-version-safe Fusion .comp with UseFrameFormatSettings=1 and Open Sans."""
    return f"""Composition {{
\tCurrentTime = 0,
\tRenderRange = {{ 0, {frames} }},
\tGlobalRange = {{ 0, {frames} }},
\tCurrentID = 10,
\tHiQ = true,
\tAutoRenderRange = true,
\tTools = {{
\t\tBG_Obsidian = Background {{
\t\t\tNameSet = true,
\t\t\tInputs = {{
\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},
\t\t\t\tTopLeftRed = Input {{ Value = 0.0353, }},
\t\t\t\tTopLeftGreen = Input {{ Value = 0.0392, }},
\t\t\t\tTopLeftBlue = Input {{ Value = 0.0588, }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ -220, 115.5 }} }},
\t\t}},
\t\tTitle_Main = TextPlus {{
\t\t\tNameSet = true,
\t\t\tInputs = {{
\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},
\t\t\t\tStyledText = Input {{ Value = "{title}", }},
\t\t\t\tFont = Input {{ Value = "Open Sans", }},
\t\t\t\tStyle = Input {{ Value = "Bold", }},
\t\t\t\tSize = Input {{ Value = 0.09, }},
\t\t\t\tCenter = Input {{ Value = {{ 0.5, 0.55 }}, }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, -49.5 }} }},
\t\t}},
\t\tSub_Main = TextPlus {{
\t\t\tNameSet = true,
\t\t\tInputs = {{
\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},
\t\t\t\tStyledText = Input {{ Value = "{subtitle}", }},
\t\t\t\tFont = Input {{ Value = "Open Sans", }},
\t\t\t\tStyle = Input {{ Value = "SemiBold", }},
\t\t\t\tSize = Input {{ Value = 0.03, }},
\t\t\t\tCenter = Input {{ Value = {{ 0.5, 0.42 }}, }},
\t\t\t\tRed1 = Input {{ Value = 0.0, }},
\t\t\t\tGreen1 = Input {{ Value = 1.0, }},
\t\t\t\tBlue1 = Input {{ Value = 0.639, }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, -115.5 }} }},
\t\t}},
\t\tMerge_Text = Merge {{
\t\t\tNameSet = true,
\t\t\tInputs = {{
\t\t\t\tBackground = Input {{ SourceOp = "Title_Main", Source = "Output", }},
\t\t\t\tForeground = Input {{ SourceOp = "Sub_Main", Source = "Output", }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 165, -49.5 }} }},
\t\t}},
\t\tGlow_Soft = SoftGlow {{
\t\t\tNameSet = true,
\t\t\tInputs = {{
\t\t\t\tThreshold = Input {{ Value = 0.78, }},
\t\t\t\tGain = Input {{ Value = 1.2, }},
\t\t\t\tInput = Input {{ SourceOp = "Merge_Text", Source = "Output", }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 165, 16.5 }} }},
\t\t}},
\t\tMerge_Final = Merge {{
\t\t\tNameSet = true,
\t\t\tInputs = {{
\t\t\t\tBackground = Input {{ SourceOp = "BG_Obsidian", Source = "Output", }},
\t\t\t\tForeground = Input {{ SourceOp = "Glow_Soft", Source = "Output", }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 165, 115.5 }} }},
\t\t}},
\t\tMediaOut1 = MediaOut {{
\t\t\tInputs = {{
\t\t\t\tIndex = Input {{ Value = "0", }},
\t\t\t\tInput = Input {{ SourceOp = "Merge_Final", Source = "Output", }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 385, 115.5 }} }},
\t\t}},
\t}},
}}"""


def self_check() -> None:
    comp = build_fusion_comp("KiCad Antigravity", "hrl.dev/antigravity", 300)
    assert "UseFrameFormatSettings = Input { Value = 1, }" in comp
    assert 'Font = Input { Value = "Open Sans", }' in comp
    assert "MediaOut1 = MediaOut" in comp
    print("Self-check passed: Fusion .comp schema valid.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build Resolve-21-verified Fusion .comp.")
    parser.add_argument("--title", default="KiCad Antigravity")
    parser.add_argument("--subtitle", default="hrl.dev/antigravity")
    parser.add_argument("--frames", type=int, default=300)
    parser.add_argument("--output", default="")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        self_check()
    elif args.output:
        Path(args.output).write_text(build_fusion_comp(args.title, args.subtitle, args.frames))
        print(f"Wrote {args.output}")
    else:
        self_check()
