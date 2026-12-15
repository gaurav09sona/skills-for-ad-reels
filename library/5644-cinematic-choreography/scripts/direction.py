# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3","opencv-python-headless==4.14.0.94"]
# ///
"""Offline inspection for both MCPs. Run with uv run direction.py --help."""
import argparse, hashlib, json, math, os, shutil, subprocess, tempfile
from pathlib import Path
import cv2
import numpy as np

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def write(path, data):
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(f.name, path)

def inspect(path, out, revision, cut, variant, boundaries):
    out.mkdir(parents=True,exist_ok=True)
    source = digest(path)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    has_audio=any(v['codec_type']=='audio' for v in meta['streams'])
    cap=cv2.VideoCapture(str(path))
    fps=cap.get(cv2.CAP_PROP_FPS)
    if not fps: raise ValueError('No video')
    cv2.setNumThreads(2)
    prev=None
    values=[]
    fingerprints=[]
    frames=[]
    rolls=[]
    while True:
        ok,picture=cap.read()
        if not ok: break
        small=cv2.resize(picture,(48,64),interpolation=cv2.INTER_AREA)
        luma=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
        delta=cv2.absdiff(small,prev).mean() if prev is not None else 0
        values.append(float(delta))
        if len(values)==1 or len(values)%max(1,round(fps/2))==0:
            fingerprints.append(luma[:48].astype(float).flatten())
            frames.append(len(values)-1)
            # Report apparent horizon from long segments. Perspective and art direction can mislead.
            edges=cv2.Canny(cv2.resize(picture,(180,320)),70,170)
            lines=cv2.HoughLinesP(edges,1,np.pi/180,42,minLineLength=65,maxLineGap=5)
            if lines is not None and len(lines)>=3:
                angles=[(math.degrees(math.atan2(y2-y,x2-x))+45)%90-45 for x,y,x2,y2 in lines.reshape(-1,4)]
                if abs(np.median(angles))>=5:rolls.append(len(values)-1)
        prev=small
    cap.release()
    count=len(values)
    if count<2: raise ValueError('No decodable passage')
    if boundaries is not None:
        cuts=sorted(set(json.loads(boundaries.read_text())))
        if any(type(c)!=int or not 0<c<count for c in cuts): raise ValueError('Invalid incoming frame')
    else:
        cuts=[i for i,v in enumerate(values) if v>18 and v==max(values[max(0,i-2):i+3])]
    audio=np.array([])
    if has_audio:
        audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','16000','-ac','1','-f','s16le','-']),dtype='<i2')
    def sound(a,b):
        x=audio[int(a/fps*16000):int(b/fps*16000)]
        if not len(x):return None
        return dict(audioSha256=hashlib.sha256(x.tobytes()).hexdigest(),peak=int(np.abs(x.astype(int)).max()),
                    rms=round(float(np.mean(x.astype(float)**2)**.5),1))
    mid=np.array(fingerprints)
    mid-=mid.mean(axis=1,keepdims=True)
    mid/=np.maximum(1,np.linalg.norm(mid,axis=1,keepdims=True))
    repeats=[]
    for i,f in enumerate(frames):
        if i<5:continue
        scores=np.einsum("ij,j->i",mid[max(0,i-240):i-4],mid[i])
        if scores.max()>.87:repeats.append([frames[max(0,i-240)+int(scores.argmax())],f])
    edges=sorted(set([0,*cuts,count,*range(0,count,max(1,round(fps*3)))]))
    beats=[]
    for index,(a,b) in enumerate(zip(edges,edges[1:])):
        flags=[]
        if np.mean(values[a+1:b] or [0])<.8 and b-a>=fps:flags.append('hold')
        if any(a<=f<b for _,f in repeats):flags.append('recurring layout')
        if a in cuts and sum(a-f<fps and f<=a for f in cuts)>1:flags.append('cluster')
        if any(a<=f<b for f in rolls):flags.append('check horizon')
        levels=sound(a,b)
        if not levels or levels['peak']<100:flags.append('quiet')
        if levels and levels['peak']>=32767:flags.append('peak')
        beats.append(dict(id=f'b{index+1:03}',start=a,end=b,boundary=a in cuts,flags=flags,audio=levels,
                          samples=sorted(set([max(a-1,0),a,(a+b)//2,b-1]))))
    # Decode sequentially a second time to avoid keyframe seeking inaccuracies.
    needed={n for beat in beats for n in beat['samples']}
    handoffs={n:[max(0,n-round(fps*.5)),n-1,n,min(count-1,n+round(fps*.5))] for n in cuts}
    needed.update(f for group in handoffs.values() for f in group)
    cap=cv2.VideoCapture(str(path))
    hashes={}
    strip=[]
    for n in range(count):
        ok,img=cap.read()
        if not ok:raise ValueError('Incomplete second decode')
        if n not in needed:continue
        h,w=img.shape[:2]
        thumb=cv2.resize(img,(round(w*320/h),320),interpolation=cv2.INTER_AREA)
        name=f'f{n}.jpg'
        if not cv2.imwrite(str(out/name),thumb):raise IOError(name)
        hashes[str(n)]=digest(out/name)
        card=cv2.copyMakeBorder(thumb,24,0,0,0,cv2.BORDER_CONSTANT)
        cv2.putText(card,f'{n/fps:.2f}s  f{n}',(4,17),cv2.FONT_HERSHEY_SIMPLEX,.44,(240,240,240))
        strip.append(card)
        if len(strip)==20 or n==max(needed):
            cells=strip+[np.zeros_like(card)]*((-len(strip))%5)
            cv2.imwrite(str(out/f'sheet-{n:07}.jpg'),np.vstack([np.hstack(cells[i:i+5]) for i in range(0,len(cells),5)]))
            strip=[]
    cap.release()
    for start in range(0,len(cuts),6):
        rows=[]
        for n in cuts[start:start+6]:
            row=np.hstack([cv2.imread(str(out/f'f{i}.jpg')) for i in handoffs[n]])
            row=cv2.copyMakeBorder(row,24,0,0,0,cv2.BORDER_CONSTANT)
            cv2.putText(row,f'{n/fps:.2f}s   f{n}    lead / out / in / follow',(4,17),cv2.FONT_HERSHEY_SIMPLEX,.48,(255,255,255))
            rows.append(row)
        cv2.imwrite(str(out/f'joins-{start:04}.jpg'),np.vstack(rows))
    if digest(path)!=source:raise ValueError('Export changed during decode')
    data=dict(cut=cut,variant=variant,revision=revision,sha256=source,frames=count,fps=fps,
              boundarySource='timeline' if boundaries else 'estimated',repeats=repeats,beats=beats,images=hashes)
    write(out/'inspection.json',data)
    shutil.copyfile(path,out/('movie'+path.suffix.lower()))
    return data

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('movie',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--cut',required=True)
    p.add_argument('--revision',required=True,type=int)
    p.add_argument('--variant',default='master')
    p.add_argument('--boundaries',type=Path,help='JSON array of incoming frame numbers from the exact timeline')
    a=p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):p.error('Use a new directory for each export')
    if a.movie.suffix.lower() not in ('.mp4','.webm','.mov','.m4v'):p.error('Expected a video')
    result=inspect(a.movie.resolve(),a.out,a.revision,a.cut,a.variant,a.boundaries)
    print(result['sha256'],len(result['beats']),'inspection ranges. Estimates are prompts for review only.')
