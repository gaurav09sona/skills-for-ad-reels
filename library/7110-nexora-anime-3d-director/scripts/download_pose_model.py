#!/usr/bin/env python3
"""Download the official MediaPipe Pose Landmarker Full .task model."""
import argparse, hashlib, urllib.request
from pathlib import Path
URL='https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task'
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',default='models/mocap/pose_landmarker_full.task');a=ap.parse_args()
    out=Path(a.output).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists() and out.stat().st_size>1_000_000:
        print(f'MediaPipe model already exists: {out} ({out.stat().st_size:,} bytes)');return
    req=urllib.request.Request(URL,headers={'User-Agent':'NEXORA-Animation-Engine/1.8'})
    with urllib.request.urlopen(req,timeout=180) as r, out.open('wb') as f:
        while True:
            chunk=r.read(1024*1024)
            if not chunk:break
            f.write(chunk)
    if out.stat().st_size<1_000_000:
        out.unlink(missing_ok=True);raise SystemExit('Downloaded model is too small; refusing to keep it.')
    print(f'Downloaded official MediaPipe Pose Landmarker model: {out} ({out.stat().st_size:,} bytes)')
if __name__=='__main__':main()
