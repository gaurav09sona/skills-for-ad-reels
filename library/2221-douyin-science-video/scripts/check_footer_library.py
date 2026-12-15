"""Mechanical checks of every real motion, including unused public actions."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image
import argparse
from footer_ip_v2 import iter_sprites
_parser=argparse.ArgumentParser(add_help=False);_parser.add_argument('--story',type=Path);_args,_remaining=_parser.parse_known_args()
ROOT=(_args.story or Path.cwd()).resolve();BASE=ROOT/'assets/footer-ip'

def check(lib,base=BASE,require_complete=True):
    ids=set();count=0;missing=[];offsets=[];scale=lib['displayScale']
    for m in lib['motions']:
        assert m['id'] not in ids;ids.add(m['id'])
        if not m.get('frames'):missing.append(m['id']);continue
        main_frames = m['frames']
        duration = sum(f['durationFrames'] for f in main_frames)
        primary_files = {f['file'] for f in main_frames}
        alternatives = [f for f in iter_sprites(m) if f['file'] not in primary_files]
        assert m.get('entryPose') and m.get('exitPose'),m['id']
        for f in [*main_frames, *alternatives]:
            path=base/f['file'];assert path.is_file(),path
            with Image.open(path) as im:
                assert im.mode=='RGBA' and im.size==(512,512),(path,im.mode,im.size)
                a=np.array(im)[:,:,3];b=im.getchannel('A').getbbox()
            assert b and (a==0).any(),(path,'not a transparent pose')
            assert b[0]>=24 and b[2]<=488 and b[1]>=24 and b[3]<=488,(path,b)
            assert (b[2]-b[0])*scale<=240+1e-8,(path,'width',b)
            displayed=Image.open(path).resize((round(512*scale),)*2,Image.Resampling.LANCZOS).getchannel('A').getbbox()
            assert displayed[2]-displayed[0]<=240,(path,'resampled alpha width',displayed)
            assert isinstance(f['durationFrames'],int) and f['durationFrames']>0
            ax,ay=f['footAnchorPx'];assert 0<=ax<512 and 0<=ay<512
            if f.get('alphaBounds'):assert list(b)==f['alphaBounds']
            offsets.append([(b[0]-ax)*scale,(b[2]-ax)*scale,(b[1]-ay)*scale,(b[3]-ay)*scale])
            count+=1
        if not m.get('reused'):assert duration==m['durationFrames'],(m['id'],duration)
        if m['id'].startswith('walk-'):assert m['cycleTravelPx']>0
        if m['id']=='small-hop':
            keys=m['trajectory']['keyframes'];assert keys[0][1:]==keys[-1][1:]==[0,0]
            assert min(k[2] for k in keys)==-60 and duration==42
        if m['id'] in ('seated-roll','somersault'):assert len(m['frames'])>=18
    for name,s in lib['sourceAssets'].items():
        image=Image.open(base/s['file']).convert('RGBA');alpha=np.array(image)[:,:,3]>0
        mask=np.array(Image.open(base/s['contentMaskFile']))>0;assert np.array_equal(alpha,mask)
        union=np.zeros(mask.shape,bool)
        for cell in s['cells']:
            x,y,w,h=cell['cropRect'];frame=np.array(Image.open(base/cell['outputFile']))[:,:,3]>0
            assert [w,h]==[512,512] and np.array_equal(mask[y:y+h,x:x+w],frame)
            union[y:y+h,x:x+w]|=frame
        assert np.array_equal(union,mask)
    if require_complete:assert not missing,('missing actual motion assets',missing)
    return {'motionVersions':len(ids),'actualFrames':count,'awaiting':missing,'allMotionRootRange':[math.ceil(80-min(v[0] for v in offsets))+1,math.floor(1000-max(v[1] for v in offsets))-1]}

if __name__=='__main__':
    import sys
    print(json.dumps(check(json.loads((BASE/'library.json').read_text()),require_complete='--available' not in sys.argv),ensure_ascii=False))
