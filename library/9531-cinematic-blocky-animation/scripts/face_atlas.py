"""Generate an original flat RGBA expression atlas and per-tile UV rectangles."""
from __future__ import annotations

import argparse
import sys
import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw


@dataclass(frozen=True)
class Pose:
    eye: float = 1.0
    brow_y: float = 0.0
    brow_slant: float = 0.0
    pupil: float = 1.0
    look_x: float = 0.0
    mouth_open: float = 0.0
    mouth_curve: float = 0.0
    mouth_width: float = 1.0
    eyes: str = "open"
    accent: str = ""
    teeth: bool = False
    round_mouth: bool = False


POSES = {
    "neutral": Pose(mouth_curve=.032, mouth_width=.72),
    "happy_smile": Pose(eye=.86, brow_y=-.02, mouth_open=.057, mouth_curve=.078, teeth=True),
    "laugh": Pose(brow_y=-.036, eyes="smile", mouth_open=.148, mouth_curve=.06, teeth=True),
    "surprised": Pose(eye=1.28, brow_y=-.055, pupil=.72, mouth_open=.125, mouth_width=.45, round_mouth=True),
    "worried": Pose(eye=.83, brow_y=-.022, brow_slant=-.068, mouth_curve=-.072, mouth_width=.78),
    "scared": Pose(eye=1.18, brow_y=-.039, brow_slant=-.052, pupil=.55, mouth_open=.075, mouth_curve=-.055),
    "angry": Pose(eye=.74, brow_y=.028, brow_slant=.076, pupil=.72, mouth_open=.049, mouth_curve=-.062, teeth=True),
    "sad": Pose(eye=.67, brow_slant=-.062, look_x=-.15, mouth_curve=-.049, mouth_width=.67),
    "determined": Pose(eye=.70, brow_y=.018, brow_slant=.055, mouth_curve=.015, mouth_width=.72),
    "embarrassed": Pose(eye=.65, look_x=-.74, mouth_curve=.018, mouth_width=.52, accent="blush"),
    "confused": Pose(eye=.83, brow_y=-.015, look_x=.60, mouth_curve=.005, mouth_width=.58, eyes="uneven"),
    "sleepy": Pose(eyes="rest", brow_y=.033, mouth_width=.59, mouth_curve=.009),
    "mischievous": Pose(eye=.70, eyes="uneven", look_x=.56, mouth_curve=.062, mouth_width=.83),
    "crying": Pose(eye=.81, brow_slant=-.075, mouth_open=.119, mouth_curve=-.042, accent="tears"),
    "panic": Pose(eye=1.31, brow_y=-.062, brow_slant=-.038, pupil=.48, mouth_open=.175, mouth_width=.68, round_mouth=True),
}


def quad(a, b, c):
    return [tuple((1-t)**2*x + 2*(1-t)*t*y + t*t*z for x,y,z in zip(a,b,c)) for t in (i/32 for i in range(33))]


def draw_pose(tile_size, pose, eye_scale, mouth_scale, spacing, ink, iris):
    work = tile_size * 2
    image = Image.new("RGBA", (work, work))
    draw = ImageDraw.Draw(image)

    def px(point):
        return tuple(round(v * work) for v in point)

    def oval(x, y, rx, ry, color, outline=None, weight=.008):
        draw.ellipse((*px((x-rx, y-ry)), *px((x+rx, y+ry))), fill=color, outline=outline, width=max(1,round(weight*work)))

    def line(points, weight, color=ink):
        draw.line([px(p) for p in points], fill=color, width=round(weight*work), joint="curve")
        for x,y in (points[0],points[-1]):
            oval(x,y,weight*.5,weight*.5,color)

    for side in (-1,1):
        x = .5 + side * spacing * .5
        y = .43
        rx = .093 * eye_scale
        ry = .091 * eye_scale * pose.eye
        brow = .294 + pose.brow_y + (.028 * side if pose.eyes == "uneven" else 0)
        slant = side*pose.brow_slant
        line(quad((x-rx,brow+slant/2),(x,brow-.047),(x+rx,brow-slant/2)),.024)
        if pose.eyes in {"smile","rest"}:
            h = -.093 if pose.eyes == "smile" else .055
            line(quad((x-rx,y+.015),(x,y+h),(x+rx,y+.015)),.021)
        else:
            if pose.eyes == "uneven" and side == 1:
                ry *= .76
            oval(x,y,rx,ry,"#fff5e4",ink)
            iris_r=min(rx*.52,ry*.77)*pose.pupil
            pupil_x=x+pose.look_x*(rx-iris_r)*.68
            oval(pupil_x,y,iris_r,iris_r,iris)
            oval(pupil_x,y,iris_r*.59,iris_r*.62,ink)
            oval(pupil_x-iris_r*.31,y-iris_r*.34,iris_r*.23,iris_r*.23,"#fff9ea")
        if pose.accent == "blush":
            oval(x+side*.036,.55,.053,.023,"#ec7d80")
        if pose.accent == "tears":
            oval(x+side*.038,.56,.021,.049,"#79c7ec")
            oval(x+side*.041,.544,.008,.016,"#d6f5fa")

    half = .16 * mouth_scale * pose.mouth_width
    center_y = .65
    left = (.5-half,center_y)
    right = (.5+half,center_y)
    top = quad(left,(.5,center_y+pose.mouth_curve-pose.mouth_open),right)
    if pose.round_mouth:
        oval(.5,center_y+.014,half*.81,pose.mouth_open*.44,ink)
    elif pose.mouth_open:
        bottom = quad(left,(.5,center_y+pose.mouth_curve+pose.mouth_open),right)
        draw.polygon([px(point) for point in top+bottom[::-1]],fill=ink)
        if pose.teeth:
            a,b=top[4],top[-5]
            edge=quad(b,(.5,center_y+pose.mouth_curve*.76),a)
            draw.polygon([px(point) for point in top[4:-4]+edge],fill="#fff5e4")
    else:
        line(top,.016)
    return image.resize((tile_size,tile_size),Image.Resampling.LANCZOS)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path,help="New .png path. Writes matching .json beside it.")
    parser.add_argument("--family",default="CF-TEEN",help="Family ID in character-presets-v4.json")
    parser.add_argument("--states",nargs="+",choices=POSES,default=list(POSES))
    parser.add_argument("--tile",type=int,default=768,choices=(256,512,768,1024))
    parser.add_argument("--spacing",type=float,default=.28,help="Distance between eyes in tile UVs, 0.24 to 0.40")
    parser.add_argument("--ink",default="#352331")
    parser.add_argument("--iris",default="#784a32")
    args=parser.parse_args()
    metadata=args.output.with_suffix(".json")
    if args.output.suffix.lower()!=".png" or args.output.exists() or metadata.exists():
        parser.error("choose a new .png path with no existing matching .json")
    if not .24 <= args.spacing <= .40 or len(set(args.states)) != len(args.states):
        parser.error("use spacing between 0.24 and 0.40 and select unique states")
    preset_file=Path(__file__).resolve().parents[1]/"assets/presets/character-presets-v4.json"
    families={family["id"]:family for family in json.loads(preset_file.read_text(encoding="utf-8"))["families"]}
    if args.family not in families:
        parser.error("unknown family ID: "+args.family)
    family=families[args.family]
    try:
        ink,iris=map(ImageColor.getrgb,(args.ink,args.iris))
    except ValueError as exc:
        parser.error(str(exc))

    padding=8
    pitch=args.tile+2*padding
    cols=min(4,len(args.states))
    rows=(len(args.states)+cols-1)//cols
    width,height=cols*pitch,rows*pitch
    atlas=Image.new("RGBA",(width,height))
    tiles={}
    for index,name in enumerate(args.states):
        x,y=(index%cols)*pitch+padding,(index//cols)*pitch+padding
        tile=draw_pose(args.tile,POSES[name],family["eye_scale"],family["mouth_width"],args.spacing,ink,iris)
        atlas.paste(tile,(x,y))
        tiles[name]={
            "pixel_box":[x,y,x+args.tile,y+args.tile],
            "uv_blender":[x/width,1-(y+args.tile)/height,(x+args.tile)/width,1-y/height],
        }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    atlas.save(args.output)
    metadata.write_text(json.dumps({"family":args.family,"atlas_px":[width,height],"tiles":tiles},indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    if any(arg == "--identity" or arg.startswith("--identity=") for arg in sys.argv[1:]):
        from face_v5 import main as run_v5
        run_v5()
    else:
        main()
