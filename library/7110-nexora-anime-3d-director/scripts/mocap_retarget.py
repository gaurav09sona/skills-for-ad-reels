#!/usr/bin/env python3
"""Retarget MediaPipe world landmarks into NEXORA humanoid joint keyframes (approximate)."""
from __future__ import annotations
import argparse,json,math,re
from pathlib import Path

def angle(a,b):
    dx=float(b['x'])-float(a['x']);dy=float(b['y'])-float(a['y'])
    return math.atan2(-dy,dx)

def midpoint(a,b):return {'x':(a['x']+b['x'])/2,'y':(a['y']+b['y'])/2,'z':(a['z']+b['z'])/2}

def smooth_rows(rows,alpha=.42):
    if not rows:return rows
    out=[];prev=None
    for row in rows:
        if prev is None:cur=row.copy()
        else:cur={k:(alpha*row[k]+(1-alpha)*prev[k] if isinstance(row[k],(int,float)) else row[k]) for k in row}
        out.append(cur);prev=cur
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--input',required=True);ap.add_argument('--project',required=True);ap.add_argument('--character-id',required=True);ap.add_argument('--pose-index',type=int,default=0);ap.add_argument('--smooth',type=float,default=.42);a=ap.parse_args()
    mocap=json.loads(Path(a.input).read_text(encoding='utf-8'));project_path=Path(a.project).resolve();project=json.loads(project_path.read_text(encoding='utf-8'))
    char=next((c for c in project.get('characters',[]) if c.get('characterId')==a.character_id),None)
    if not char:raise SystemExit(f'Unknown characterId: {a.character_id}')
    samples=[]
    for row in mocap.get('poses',[]):
        poses=row.get('poses',[])
        if a.pose_index>=len(poses):continue
        pts=poses[a.pose_index].get('worldLandmarks') or []
        if len(pts)<33:continue
        # MediaPipe Pose indices: nose 0; shoulders 11/12; elbows 13/14; wrists 15/16; hips 23/24; knees 25/26; ankles 27/28.
        nose=pts[0];ls,rs=pts[11],pts[12];le,re=pts[13],pts[14];lh,rh=pts[23],pts[24];lk,rk=pts[25],pts[26];la,ra=pts[27],pts[28]
        shoulder=midpoint(ls,rs);hip=midpoint(lh,rh)
        torso_angle=math.atan2(shoulder['z']-hip['z'],max(.001,shoulder['y']-hip['y']))
        left_arm=angle(ls,le);right_arm=angle(rs,re);left_leg=angle(lh,lk);right_leg=angle(rh,rk)
        # Reference coordinates are relative. Normalize body scale with shoulder width before mapping.
        shoulder_width=max(.05,math.sqrt((ls['x']-rs['x'])**2+(ls['y']-rs['y'])**2+(ls['z']-rs['z'])**2))
        root_x=(hip['x']/shoulder_width)*.75;root_y=0.0;root_z=(hip['z']/shoulder_width)*.30
        samples.append({'time':float(row['timeSeconds']),'rootX':root_x,'rootZ':root_z,'torso':torso_angle,'head':math.atan2(nose['x']-shoulder['x'],max(.05,shoulder['y']-nose['y'])),'leftArm':left_arm,'rightArm':right_arm,'leftLeg':left_leg,'rightLeg':right_leg})
    if not samples:raise SystemExit('No suitable pose samples found for requested pose-index.')
    values=smooth_rows(samples,max(.05,min(.95,a.smooth)))
    keyframes=[]
    for r in values:
        keyframes.append({'time':round(r['time'],5),'position':[round(r['rootX'],4),0,round(r['rootZ'],4)],'headRotation':[0,round(r['head']*.25,4),0],'torsoRotation':[round(r['torso']*.25,4),0,0],'leftArmRotation':[0,0,round(r['leftArm']*.45,4)],'rightArmRotation':[0,0,round(r['rightArm']*.45,4)],'leftLegRotation':[0,0,round(r['leftLeg']*.25,4)],'rightLegRotation':[0,0,round(r['rightLeg']*.25,4)]})
    motion_path=project_path.parent/'animation'/'motion_plan.json';motion=json.loads(motion_path.read_text(encoding='utf-8'))
    inserted=0
    for scene in motion.get('scenes',[]):
        for shot in scene.get('shots',[]):
            for actor in shot.get('actors',[]):
                if actor.get('characterId')==a.character_id:
                    actor['jointKeyframes']=keyframes;actor['mocapSource']=str(Path(a.input).resolve());actor['mocapRetarget']='mediapipe-world-landmarks-approximate-v1';inserted+=1
    if not inserted:raise SystemExit('No actor entry for this character was found in the motion plan.')
    motion_path.write_text(json.dumps(motion,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    report={'status':'retargeted-approximate','characterId':a.character_id,'samples':len(keyframes),'actorEntriesUpdated':inserted,'coordinateScale':'normalized using shoulder width; cleanup required','warnings':['This is a lightweight approximate retargeter, not a full inverse-kinematics solve.','Check foot sliding, joint limits, orientation and camera-facing direction before rendering.']}
    safe_id=re.sub(r'[^A-Za-z0-9_-]+','_',a.character_id).strip('_') or 'character'
    (project_path.parent/'animation'/f'mocap_report_{safe_id}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
