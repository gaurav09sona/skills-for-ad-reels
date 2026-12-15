# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.10,<6"]
# ///
"""Build source-frame evidence for each claim, without assigning verdicts."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
import cv2
import numpy as np

def build(source, verification, out, brief):
    proof = verification['proof']
    with source.open('rb') as f:
        sha = hashlib.file_digest(f, 'sha256').hexdigest()
    if sha != proof['candidateSha256']:
        raise ValueError('Candidate changed')
    video = cv2.VideoCapture(str(source))
    fps = video.get(cv2.CAP_PROP_FPS)
    count = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    if count < 3 or fps <= 0 or abs(proof['durationSeconds'] * fps - count) > .5:
        raise ValueError('Check source duration and constant frame rate')
    out.mkdir(parents=True, exist_ok=False)
    checks = []
    groups = {}
    for r in verification['reports']:
        for i, claim in enumerate(r['decision']['defects']):
            t = claim['seconds']
            if not 0 <= t <= proof['durationSeconds']:
                raise ValueError('Out of range claim')
            center = min(count-1, math.floor(t*fps))
            start = max(0,min(center-1,count-3))
            samples = list(range(start,start+3))
            checks.append(dict(providerRequestId=r['providerRequestId'],index=i,axis='',decision='',intent='',
                               subject='',reference='',evidence='',
                               samples=[dict(frame=n,subject='',reference='') for n in samples]))
            groups[center] = sorted(set(samples + [max(0,center-round(fps/2)), min(count-1,center+round(fps/2))]))
    needed = {n for frames in groups.values() for n in frames}
    for center in groups:
        needed.update(range(max(0,center-6),min(count,center+7)))
    tiles = {}
    for n in range(count):
        ok, image = video.read()
        if not ok:
            raise ValueError('Incomplete decode')
        if n not in needed:
            continue
        if not cv2.imwrite(str(out/f'{n}.png'),image):
            raise OSError('Frame write failed')
        scale = min(1,360/image.shape[1])
        tile = cv2.resize(image,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
        tile = cv2.copyMakeBorder(tile,32,0,0,0,cv2.BORDER_CONSTANT)
        cv2.putText(tile,f'{n}   {n/fps:.3f}s',(5,23),cv2.FONT_HERSHEY_SIMPLEX,.58,(255,255,255),1,cv2.LINE_AA)
        tiles[n] = tile
    video.release()
    for center, frames in groups.items():
        if not cv2.imwrite(str(out/f'claim-{center}.jpg'), np.hstack([tiles[n] for n in frames])):
            raise OSError('Sheet write failed')
    (out/'draft.json').write_text(json.dumps(dict(candidateSha256=sha,fps=fps,brief=brief,checks=checks),indent=2))

AXES = {'identity','wardrobe','attachment','lighting','geography','camera','other','expression','occlusion'}

def measure(source, spec, center, axis):
    """Measure edges in explicit native ROIs. A missing or mixed mask needs human review."""
    start, end = spec['start'], spec['end']
    if not 7 <= end-start+1 <= 120 or start < 0:
        raise ValueError('Use 7–120 consecutive frames')
    video=cv2.VideoCapture(str(source))
    last=int(video.get(cv2.CAP_PROP_FRAME_COUNT))-1
    radius=1 if axis=="occlusion" else 3
    if end>last or start>max(0,center-radius) or end<min(last,center+radius):
        raise ValueError(f'Span the reported frame with {radius} neighbors on each side')
    video.set(cv2.CAP_PROP_POS_FRAMES,start)
    track=[]
    for n in range(start,end+1):
        ok,img=video.read()
        if not ok:raise ValueError('Incomplete measurement decode')
        row={'frame':n}
        for name in ('feature','anchor','background'):
            m=spec[name]
            x,y,w,h=m['roi']
            if not 0<=x<x+w<=img.shape[1] or not 0<=y<y+h<=img.shape[0]:
                raise ValueError('ROI outside native frame')
            patch=cv2.cvtColor(img[y:y+h,x:x+w],cv2.COLOR_BGR2RGB)
            mask=cv2.inRange(patch,tuple(m['low']),tuple(m['high']))
            ys,xs=np.where(mask>0)
            if len(xs)<3:raise ValueError(f'{name} absent at {n}. Adjust the mask or leave unresolved.')
            if axis=='expression' and name!='background':
                # Ignore border fragments (jaw, hair) but never combine contours.
                _,labels,stats,_=cv2.connectedComponentsWithStats(mask,connectivity=8)
                whole=[i for i,(u,v,bw,bh,area) in enumerate(stats)
                       if i and area>=3 and u>0 and v>0 and u+bw<w and v+bh<h]
                if len(whole)!=1:
                    raise ValueError(f'{name} clipped or mixed at {n}. Isolate one complete feature.')
                ys,xs=np.where(labels==whole[0])
            row[name]=int({'top':y+ys.min(),'bottom':y+ys.max(),'left':x+xs.min(),
                           'right':x+xs.max(),'height':ys.max()-ys.min(),'width':xs.max()-xs.min()}[m['edge']])
        track.append(row)
    video.release()
    return track


def submit(source,verification,out,brief,edited):
    """Construct the tool arguments from immutable proof and user observations."""
    with source.open('rb') as f:
        sha=hashlib.file_digest(f,'sha256').hexdigest()
    video=cv2.VideoCapture(str(source))
    fps=video.get(cv2.CAP_PROP_FPS)
    last=int(video.get(cv2.CAP_PROP_FRAME_COUNT))-1
    video.release()
    if (sha!=verification['proof']['candidateSha256'] or edited['candidateSha256']!=sha
        or edited['fps']!=fps or edited['brief']!=brief or abs(verification['proof']['durationSeconds']*fps-last-1)>.5):
        raise ValueError('Candidate, timebase or brief changed')
    def text(v):
        if not isinstance(v,str) or not 0<len(v.strip())<=600:raise ValueError('Supply 1–600 characters of evidence')
        return v.strip()
    claims={(r['providerRequestId'],i):min(last,math.floor(d['seconds']*fps))
            for r in verification['reports'] for i,d in enumerate(r['decision']['defects'])}
    checks=[]
    for raw in edited['checks']:
        key=(raw['providerRequestId'],raw['index'])
        if key not in claims:raise ValueError('Unknown or duplicate receipt index')
        center=claims.pop(key)
        if raw['decision'] in ('','pending','unverified'):continue
        c={n:text(raw[n]) for n in ['subject','reference','axis','decision','evidence']}
        c.update(providerRequestId=key[0],index=key[1])
        if c['axis'] not in AXES or c['decision'] not in ('confirmed','disproved','intentional'):
            raise ValueError('Use a supported axis and decision')
        if c['subject'].lower()==c['reference'].lower():raise ValueError('Supply distinct landmarks')
        if c['decision']=='intentional':
            intent=raw.get('intent')
            if not intent:
                quotes=re.findall(r'["“]([^"”]+)["”]',c['evidence'])
                matches=[q for q in quotes if q in brief]
                if len(matches)!=1:raise ValueError('Supply the exact intentional change in intent')
                intent=matches[0]
            c['intent']=text(intent)
            if c['intent'] not in brief:raise ValueError('Intent is absent from the original brief')
        c['samples']=[dict(frame=s['frame'],subject=text(s['subject']),reference=text(s['reference'])) for s in raw['samples']]
        ns=[s['frame'] for s in c['samples']]
        if (not 3<=len(ns)<=12 or any(type(n)!=int or n<0 or n>min(last,72000) for n in ns)
            or ns!=sorted(set(ns)) or not {max(0,center-1),center,min(last,center+1)}.issubset(ns)):
            raise ValueError('Include the claim frame and its neighbors in order')
        if c['axis'] in ('expression','occlusion'):
            if not raw.get('measure'):raise ValueError('Supply a measure specification or leave pending')
            c['track']=measure(source,raw['measure'],center,c['axis'])
            print('Claim',key[1],c['axis'],'frames and relative pixels',
                  [(s['frame'],s['feature']-s['anchor'],s['feature']-s['background']) for s in c['track']])
        checks.append(c)
    v=dict(proof=verification['proof'],reports=verification['reports'])
    if checks:v['adjudication']=dict(candidateSha256=sha,fps=fps,brief=text(brief),checks=checks)
    with out.open('x') as f:json.dump(dict(action='verify_picture',verification=v),f,indent=2)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ['source','verification','out']:
        parser.add_argument(arg,type=Path)
    parser.add_argument('--brief',required=True)
    parser.add_argument('--submit',type=Path,help='Completed draft. Write a new verify_picture request file instead of sheets.')
    a=parser.parse_args()
    v=json.loads(a.verification.read_text())
    if a.submit:submit(a.source,v,a.out,a.brief,json.loads(a.submit.read_text()))
    else:build(a.source,v,a.out,a.brief)
