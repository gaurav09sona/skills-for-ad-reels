#!/usr/bin/env python3
"""Extract 2D and 3D body landmarks from a reference video using MediaPipe Pose Landmarker."""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--video',required=True);ap.add_argument('--model',required=True,help='MediaPipe Pose Landmarker .task model file.');ap.add_argument('--output',required=True);ap.add_argument('--max-poses',type=int,default=2);ap.add_argument('--sample-fps',type=float,default=30);a=ap.parse_args()
    video=Path(a.video).resolve();model=Path(a.model).resolve()
    if not video.exists():raise SystemExit(f'Video not found: {video}')
    if not model.exists():raise SystemExit(f'MediaPipe .task model not found: {model}')
    try:
        import cv2
        import mediapipe as mp
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision
    except ImportError:raise SystemExit('MediaPipe/OpenCV missing. Run scripts/install_optional_tools.sh mocap.')
    cap=cv2.VideoCapture(str(video))
    if not cap.isOpened():raise SystemExit(f'Cannot open reference video: {video}')
    src_fps=float(cap.get(cv2.CAP_PROP_FPS) or 30);frame_count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    options=vision.PoseLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=str(model)),running_mode=vision.RunningMode.VIDEO,num_poses=max(1,a.max_poses),output_segmentation_masks=False)
    rows=[];index=0;next_time=0.0;step=1.0/max(.1,a.sample_fps)
    with vision.PoseLandmarker.create_from_options(options) as landmarker:
        while True:
            ok,frame=cap.read()
            if not ok:break
            timestamp=index/src_fps;index+=1
            if timestamp+1e-6<next_time:continue
            next_time+=step
            rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB);mp_image=mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb)
            result=landmarker.detect_for_video(mp_image,int(round(timestamp*1000)))
            poses=[]
            image_sets=result.pose_landmarks or [];world_sets=result.pose_world_landmarks or []
            for pose_i,landmarks in enumerate(image_sets):
                world=world_sets[pose_i] if pose_i<len(world_sets) else []
                def pack(seq):return [{'x':float(p.x),'y':float(p.y),'z':float(p.z),'visibility':float(getattr(p,'visibility',1.0))} for p in seq]
                poses.append({'landmarks':pack(landmarks),'worldLandmarks':pack(world)})
            rows.append({'timeSeconds':round(timestamp,5),'timestampMs':int(round(timestamp*1000)),'poses':poses})
    cap.release()
    if not rows:raise SystemExit('No poses detected in the reference video.')
    payload={'schemaVersion':'1.0.0','engine':'MediaPipe Pose Landmarker','sourceVideo':str(video),'sourceFps':src_fps,'sampleFps':a.sample_fps,'sourceFrameCount':frame_count,'numSamples':len(rows),'coordinateSpace':'MediaPipe world landmarks plus normalized image landmarks','poses':rows,'limitations':['Pose landmarks are not a complete motion-capture solve.','Occluded joints and feet require cleanup or a dedicated mocap solver.','No face identity or speaker diarization is inferred.']}
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(payload,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':'mocap-extracted','samples':len(rows),'posesDetected':sum(len(r['poses']) for r in rows),'output':str(out.resolve())}))
if __name__=='__main__':main()
