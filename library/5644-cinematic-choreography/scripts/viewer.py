# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3","opencv-python-headless==4.14.0.94"]
# ///
"""Second viewing only. Output leads, never automatic verdicts."""
import argparse, hashlib, json, re, runpy
from pathlib import Path
import cv2
import numpy as np

def layout(frame):
    # Suppress exposure changes, ignore lower caption band, tolerate small motion.
    crop = frame[8:235, 5:-5].astype(np.float32)
    edge = cv2.magnitude(cv2.Sobel(crop, cv2.CV_32F, 1, 0), cv2.Sobel(crop, cv2.CV_32F, 0, 1))
    grid = cv2.resize(edge, (12, 16), interpolation=cv2.INTER_AREA).ravel()
    return grid - grid.mean()

def change(a, b):
    x, y = layout(a), layout(b)
    den = np.linalg.norm(x)*np.linalg.norm(y)
    if den < 1: return None
    return round(float(np.clip(1 - np.sum(x*y)/den, 0, 1)), 3)

def rotation(a, b):
    points = cv2.goodFeaturesToTrack(a, 120, .015, 6)
    if points is None or len(points) < 12: return None
    q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, points, None)
    keep = ok.ravel().astype(bool)
    if keep.sum() < 12: return None
    matrix, mask = cv2.estimateAffinePartial2D(points[keep], q[keep], ransacReprojThreshold=2)
    if matrix is None or mask.sum() < max(10, .55*keep.sum()): return None
    return round(float(np.degrees(np.arctan2(matrix[1,0],matrix[0,0]))), 2)

def inspect(folder, words):
    d = json.loads((folder/'inspection.json').read_text())
    movie, = folder.glob('movie.*')
    with movie.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!=d['sha256']: raise ValueError('Wrong movie')
    audit = runpy.run_path(str(Path(__file__).with_name('direction-audit.py')))
    checklist = audit['audit'](d, words)
    timed = [(round(audit['seconds'](a)*d['fps']),round(audit['seconds'](b)*d['fps']),t) for a,b,t in words]
    cap = cv2.VideoCapture(str(movie))
    w = max(1,round(.32*d['fps']))
    frames = []
    cv2.setNumThreads(2)
    while True:
        ok, frame = cap.read()
        if not ok: break
        frames.append(cv2.cvtColor(cv2.resize(frame,(180,320),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
    cap.release()
    if len(frames)!=d['frames']: raise ValueError('Incomplete decode')
    cuts = [b['start'] for b in d['beats'] if b['boundary']]
    joins, motion = [], []
    for start,end in zip([0]+cuts,cuts+[len(frames)]):
        if start:
            immediate = change(frames[start-1],frames[start])
            settled = change(frames[max(previous,start-w)],frames[min(end-1,start+w)])
            joins.append(dict(frame=start,seconds=round(start/d['fps'],3),immediate=immediate,settled=settled,
                contrastRisk=any(s is not None and s<.55 for s in (immediate,settled)),phrase=' '.join(t for a,b,t in timed if a<start+w*3 and b>start-w*3),
                check='Compare staging with words and inserts masked. What physically changed, and what did the viewer learn?'))
        for i in range(start,end-w,max(1,w//2)):
            angle = rotation(frames[i],frames[i+w])
            if angle is not None and abs(angle)>=3:
                motion.append(dict(start=i,end=i+w,degrees=angle,check='Track background verticals. Distinguish camera roll from moving objects.'))
        previous = start
    for p in checklist['prompts']:
        if 'cue' in p:
            p['phrase']=' '.join(t for a,b,t in timed if a<p['end']+3*w and b>p['start']-3*w)
    # A contact strip for each cue, including the lead and tail, bound to this export.
    strips=folder/'cue-review'
    strips.mkdir(exist_ok=True)
    # Keep the entire spoken clause together across cuts. Do not assume the
    # nominal noun frame establishes what was visible throughout a reference.
    phrases=[]
    for a,b,word in timed:
        if not phrases or a-phrases[-1]['end']>.38*d['fps'] or re.search(r'[.!?]$',phrases[-1]['text']) or b-phrases[-1]['start']>4*d['fps']:
            phrases.append(dict(start=a,end=b,text=word))
        else:
            phrases[-1].update(end=b,text=phrases[-1]['text']+' '+word)
    for phrase in phrases:
        a,b=phrase['start'],phrase['end']
        if b>len(frames)+1 or a>=len(frames): raise ValueError('Phrase outside movie')
        ids=sorted(set([a,min(b-1,len(frames)-1),*range(a,min(b,len(frames)),max(1,w)),*[i for c in cuts if a<c<b for i in (c-1,c)]]))
        filename=f'phrase-{a}-{b}.jpg'
        cells=[frames[i] for i in ids]
        while len(cells)%6: cells.append(np.zeros_like(cells[0]))
        if not cv2.imwrite(str(strips/filename),np.vstack([np.hstack(cells[i:i+6]) for i in range(0,len(cells),6)])):
            raise OSError('Could not save phrase strip')
        phrase.update(strip='cue-review/'+filename,samples=ids)
    checklist['phrases']=phrases
    for p in checklist['prompts']:
        if 'cue' not in p: continue
        a,b=p['start'],p['end']
        if a>=len(frames) or b>len(frames)+1: raise ValueError('Timed text outside movie')
        ids=[max(0,a-w),a,(a+b-1)//2,min(b-1,len(frames)-1),min(len(frames)-1,b+w)]
        filename=f'{a}-{b}.jpg'
        if not cv2.imwrite(str(strips/filename),np.hstack([frames[i] for i in ids])):
            raise OSError('Could not save cue strip')
        p.update(strip='cue-review/'+filename,samples=ids)
    return {**checklist,'durationSeconds':len(frames)/d['fps'],'source':d['cut'],'scale':'0 similar edge layout, 1 different. Null means insufficient texture. Compare all joins, even high scores.',
        'joins':joins,'motion':motion,'frames':len(frames),'timedTextSha256':hashlib.sha256(json.dumps(words).encode()).hexdigest() if words else None}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('words',type=Path,nargs='?')
    args=p.parse_args()
    print(json.dumps(inspect(args.folder,json.loads(args.words.read_text()) if args.words else []),indent=2))
