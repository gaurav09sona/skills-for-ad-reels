"""Bake the V5 archive's reproducible neutral/pose/motion visual tests."""
import argparse
from pathlib import Path
import json

from face_v5 import draw_face,save_atlas
from identity_v5 import REGISTRY,POSES,sample,look_at

EXPRESSIONS=[name for name in POSES if name not in ("happy_smile","laugh","mischievous_grin")]
ACTORS=("doni","emak","jaya")
MOTION=("neutral","happy","laughing","confused","shocked","angry","sad","crying","neutral")
FPS=20
BLINKS=((9,2,(0,1)),(31,3,(0,1)),(52,3,(1,)),(100,3,(0,1)))


def bake(out):
    out.mkdir(parents=True,exist_ok=True)
    atlas_dir=out/"atlas"
    atlas_dir.mkdir(exist_ok=True)
    for name,dna in REGISTRY.items():
        save_atlas(atlas_dir/(name+".png"),dna,EXPRESSIONS if name in ACTORS else ["neutral"],384 if name in ACTORS else 512)
    timeline=[(0,MOTION[0],1.0)]
    for index,state in enumerate(MOTION[1:],1):
        timeline.extend([(index*12-8,MOTION[index-1],1.0),(index*12,state,1.0)])
    folder=out/"face-motion"
    folder.mkdir(exist_ok=True)
    manifest=[]
    for frame in range(108):
        gaze=look_at((.47,-1.22,.06)) if 36<=frame<=39 else None
        state=sample(timeline,frame,blinks=BLINKS,gaze=gaze)
        draw_face(512,REGISTRY["doni"],state).save(folder/f"paint_{frame+1:04}.png")
        manifest.append({"frame":frame+1,"head_degrees":state["head"]})
    (out/"head-motion.json").write_text(json.dumps({"fps":FPS,"frames":manifest},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    bake(p.parse_args().directory)
