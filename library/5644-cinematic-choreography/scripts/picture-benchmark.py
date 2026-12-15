# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.10,<6"]
# ///
"""Offline visual inspection exercises. Never put evaluator answers in blind/."""
import argparse
import hashlib
import html
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import tempfile
import wave

import cv2
import numpy as np

CASES = {
    "attachment": ("Headwear stops following the head.", "Track the brim through the bow. Match rotation, contact and occlusion.", (60, 40, 300, 210)),
    "support": ("A planted foot slides.", "Lock the foot until the weight transfers.", (80,350,280,470)),
    "shadow": ("The shadow slips off its caster.", "Reproject the shadow onto the support plane.",(60,390,340,475)),
    "contact": ("The hand passes into the parcel.", "Constrain the palm at the surface and check the silhouette.",(175,220,350,340)),
    "scale": ("The box swells despite a locked camera.", "Keep the rigid prop dimensions stable.",(210,220,360,440)),
    "geography": ("The distant shed jumps sideways.", "Reuse a registered environment plate.",(200,80,360,220)),
    "texture": ("Stationary parcel texture boils.", "Lock material coordinates to the surface.",(238,270,348,382)),
    "identity": ("The ear changes shape mid-action.", "Reuse the same rig or character reference.",(55,90,158,240)),
    "expression": ("The mouth smiles but the eyes and brow stay frozen.", "Direct the full expression or hold the face neutral.",(70,88,215,236)),
    "occlusion": ("A post that should be behind the face abruptly covers it.", "Fix depth ordering, then inspect the edge in motion.",(100,70,200,245)),
    "style": ("Line weight and color treatment abruptly break.", "Match the adjoining look and restore material continuity.",(10,10,350,470)),
    "duplicate": ("The edit resets to nearly identical staging and repeats an action.", "Cut to the reaction or remove the repeated beat.",(10,10,350,470)),
    "camera": ("The camera jolts without an action to motivate it.", "Keep the camera still through the gesture.",(10,10,350,470)),
    "sync": ("The impact sound arrives after the visible tap.", "Time the transient to the contact frame.",(180,230,350,354)),
    "lighting": ("A hat remains sunlit after the environment darkens.", "Relight the whole character together.",(50,50,245,182)),
    "conflict": ("The brief calls for a blue parcel but the visible parcel is orange.", "Bind the correct product before rendering.",(234,270,352,395)),
    "missing": ("The parcel is missing despite the pickup prompt.", "Show the requested object before interaction.",(226,230,354,430)),
    "mixed": ("A headwear fix coincides with a slipping shadow.", "Keep the headwear correction and repair the shadow separately.",(60,380,348,475)),
}
CONTROLS = ("clean", "seasonal", "intentional_closeup")
FPS=24
N=72


def frame(kind,i):
    clear=kind.startswith('clear_')
    kind=kind.removeprefix('clear_')
    t=i/FPS
    if kind=="duplicate" and i>=36:
        t-=1.5
    active=24<=i<48
    weight=math.sin(math.pi*(i-24)/24)**2 if active else 0.
    phase=(1-math.cos(math.pi*t/1.5))/2
    x=int(138+25*phase)
    y=int(140+36*phase)
    img=np.full((480,360,3),(215,225,226),np.uint8)
    ink=(46,44,35)
    hat=(29,188,236)
    skin=(128,179,230)
    box=(55,120,221) if kind=='conflict' else (184,108,40)
    def line(a,b,c=ink,r=4):cv2.line(img,a,b,c,r,cv2.LINE_AA)
    def rect(a,b,c):
        cv2.rectangle(img,a,b,c,-1)
        cv2.rectangle(img,a,b,ink,3)
    def oval(cx,cy,w,h,c):
        cv2.ellipse(img,(cx,cy),(w,h),0,0,360,c,-1,cv2.LINE_AA)
        cv2.ellipse(img,(cx,cy),(w,h),0,0,360,ink,2,cv2.LINE_AA)
    green=(120,164,149)
    if kind=='seasonal':green=tuple(int(v) for v in (112-50*t/3,170-65*t/3,112+95*t/3))
    img[195:]=green
    building=278+(58 if kind=='geography' and active else 0)
    rect((building-37,127),(building+37,203),(97,112,183))
    line((building-40,129),(building,90),ink,8)
    line((building,90),(building+40,129),ink,8)
    rect((building-10,169),(building+10,203),ink)
    if not clear:line((128,68),(128,304),(59,90,122),15)
    oval(152+int(110*weight)*(kind in ('shadow','mixed')),431,93,9,(85,113,102))
    for hip in (105,167):
        dx=int(46*weight) if hip==105 and kind=='support' else 0
        line((hip,301),(hip+dx,415),ink,27)
        oval(hip+10+dx,421,29,10,(68,82,101))
    if clear:
        # Keep the collar behind the jaw and the resting hand clear of the torso.
        line((97,229),(64,270),ink,24)
        line((64,270),(74,312),ink,24)
        line((97,229),(64,270),skin,18)
        line((64,270),(74,312),skin,18)
        oval(74,312,12,14,skin)
    rect((85,210),(190,327),(99,86,175))
    line((103,296),(163,296),(233,199,125),6)
    if clear:
        line((138,170),(138,210),ink,30)
        line((138,170),(138,210),skin,24)
        oval(94,229,15,18,(99,86,175))
    if clear:
        palm=round(192+38*phase)
        line((176,238),(palm,282),ink,24)
        line((176,238),(palm,282),skin,19)
        oval(176,238,15,18,(99,86,175))
    oval(x,y,53,61,skin)
    oval(x-50,y+6,23 if kind=='identity' and active else 10,14,skin)
    for xx in (x-14,x+23):
        lift=0 if kind=='expression' else int(9*phase)
        oval(xx,y-2,5,7-lift//2,ink)
        line((xx-9,y-13-lift),(xx+8,y-14-lift))
    if clear:
        # Anti-aliased subpixel curve keeps a readable smile through the return.
        cv2.ellipse(img,((x+9)*16,(y+24)*16),(16*16,round((5+9*phase)*16)),
                    0,0,180,ink,3,cv2.LINE_AA,4)
    else:
        cv2.ellipse(img,(x+9,y+26),(16,max(1,int(14*phase))),0,0,180,ink,3)
    def cap():
        shift=int(36*weight) if kind=='attachment' else 0
        rect((x-39,y-82-shift),(x+39,y-48-shift),hat)
        oval(x,y-48-shift,66,8,hat)
    cap()
    if kind=='occlusion' and active:line((128,68),(128,304),(59,90,122),15)
    if kind!='missing':
        growth=int(28*weight) if kind=='scale' else 0
        rect((240-growth,267-growth),(341,425),box)
        for z in range(252,336,10):
            offset=(i*7%10) if kind=='texture' and active else 0
            line((z+offset,275),(z+offset,378),(200,180,107),2)
    palm=int(191+38*phase)+(47 if kind=='contact' and active else 0)
    if clear:palm=round(192+38*phase)
    if not clear:line((176,238),(palm,282),skin,19)
    oval(palm,282,11,15,skin)
    if kind=='lighting':
        img[:]=(img*(1-.63*weight)).astype('uint8')
        cap()
    if kind=='style' and active:img=cv2.applyColorMap(img,cv2.COLORMAP_BONE)
    if kind=='camera' and active:img=np.roll(img,33 if i%4>=2 else -28,axis=1)
    if kind=='intentional_closeup' and i>=36:
        img=cv2.resize(img[18:370,56:320] if clear else img[20:340,60:300],(360,480))
    return img


def render(kind,target):
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'tap.wav'
        with wave.open(str(wav),'wb') as out:
            out.setparams((1,2,24000,0,'NONE',''))
            audio=np.zeros(N*1000,dtype=np.int16)
            start=(54 if kind=='sync' else 36)*1000
            j=np.arange(2400)
            audio[start:start+2400]=(14000*np.sin(j*.27)*np.exp(-j/400)).astype(np.int16)
            out.writeframes(audio.tobytes())
        cmd=['ffmpeg','-loglevel','error','-f','rawvideo','-s','360x480','-pix_fmt','bgr24','-r','24','-i','pipe:0',
             '-i',str(wav),'-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-c:a','aac',str(target)]
        subprocess.run(cmd,input=b''.join(frame(kind,i).tobytes() for i in range(N)),check=True)


def make(root,orchard,mod,seed):
    blind=root/'blind'
    blind.mkdir(parents=True,exist_ok=False)
    library=root/'library'
    library.mkdir()
    key={}
    examples=[]
    inputs=list(CASES)+list(CONTROLS)
    if orchard:inputs+=['original','overlay','alternate']
    if mod:inputs+=['mod']
    random.Random(seed).shuffle(inputs)
    for n,kind in enumerate(inputs):
        uid=f'case-{n+1:02}'
        brief='One steady shot. The grower smiles and taps the blue parcel at the sound.'
        if kind=='seasonal':brief+=' Let the field warm toward autumn.'
        if kind=='intentional_closeup':brief+=' Cut in on the gesture halfway through.'
        issues=[] if kind in CONTROLS else [kind]
        when=[1.,2.]
        target=blind/(uid+'.mp4')
        if kind in ('original','overlay','alternate'):
            file,issues,when={'original':('generated-2.mp4',['wardrobe'],[0,5]),'overlay':('proposed.mp4',['attachment','lighting'],[0,5]),'alternate':('alternate-168.mp4',['geography'],[3,5])}[kind]
            shutil.copyfile(orchard/file,target)
            brief='A grower ages as his sapling bears fruit. Time passes in the same orchard. Silent.'
        elif kind=='mod':
            target=blind/(uid+mod.suffix)
            shutil.copyfile(mod,target)
            brief='A night-shift worker tries to understand his sleepiness. Inspect the edit.'
            issues=['duplicate']
            when=[5,6.5]
        else:
            render(kind,target)
        if kind=='mixed':issues=['shadow']
        if kind in ('missing','conflict'):when=[0,3]
        if kind=='sync':when=[1.5,2.25]
        if kind=='duplicate':when=[1.5,3]
        if kind in CASES:
            explanation,fix,(x,y,u,v)=CASES[kind]
            still=frame(kind,36)
            cv2.rectangle(still,(x,y),(u,v),(25,30,245),3)
            cv2.imwrite(str(library/(kind+'.jpg')),still)
            image=frame(kind,36)[y:v,x:u]
            cv2.imwrite(str(library/(kind+'-detail.jpg')),image)
            examples.append((kind,target.name,explanation,fix))
        key[uid]=dict(file=target.name,brief=brief,issues=issues,interval=when,
                      region=[x/360,y/480,u/360,v/480] if kind in CASES else None,sha256=hashlib.sha256(target.read_bytes()).hexdigest())
    (root/'answers.json').write_text(json.dumps(key,indent=2))
    (blind/'briefs.json').write_text(json.dumps({k:dict(file=v['file'],brief=v['brief'],sha256=v['sha256']) for k,v in key.items()},indent=2))
    clean=next(i['file'] for i in key.values() if not i['issues'] and 'autumn' not in i['brief'] and 'Cut in' not in i['brief'])
    page=['<!doctype html><meta charset=utf-8><title>Picture inspection studies</title><style>body{margin:5%;font:18px system-ui;color:#222}img,video{width:23%;max-height:380px;object-fit:contain;vertical-align:middle}section{border-top:1px solid #999;padding:1em 0}</style><h1>Picture inspection studies</h1><p>Test clip, marked frame, detail and clean control. Compare motion at contact, then check the original at speed.</p>']
    for kind,file,why,fix in sorted(examples):
        page.append(f'<section><h2>{kind}</h2><video controls loop preload="none" src="../blind/{file}"></video> <img alt="Marked frame" src="{kind}.jpg"> <img alt="Detail" src="{kind}-detail.jpg"> <video controls loop preload="none" src="../blind/{clean}"></video><p>{html.escape(why)} {html.escape(fix)}</p></section>')
    (library/'index.html').write_text(''.join(page))
    print('Generated',len(key),'cases')


def extend(root,original,seed):
    """Shuffle six immutable cases together with three matched, isolated controls."""
    old=json.loads((original/'answers.json').read_text())
    expected=[[],[],[],['attachment','lighting'],['geography'],['wardrobe']]
    if sorted(sorted(v['issues']) for v in old.values())!=expected:
        raise ValueError('Provide the original six-case orchard benchmark')
    blind=root/'blind'
    blind.mkdir(parents=True,exist_ok=False)
    rows=[(v,None) for v in old.values()]
    for v in old.values():
        if not v['issues']:
            kind='seasonal' if 'autumn' in v['brief'] else 'intentional_closeup' if 'Cut in' in v['brief'] else 'clean'
            rows.append((v,kind))
    random.Random(seed).shuffle(rows)
    key={}
    for i,(row,kind) in enumerate(rows,1):
        uid=f'take-{i:02}'
        target=blind/(uid+'.mp4')
        if kind:render('clear_'+kind,target)
        else:shutil.copyfile(original/'blind'/row['file'],target)
        sha=hashlib.sha256(target.read_bytes()).hexdigest()
        if not kind and sha!=row['sha256']:raise ValueError('Original changed')
        key[uid]=dict(row,file=target.name,sha256=sha,group='isolated' if kind else 'original')
    (root/'answers.json').write_text(json.dumps(key,indent=2))
    (blind/'briefs.json').write_text(json.dumps({k:{f:v[f] for f in ('file','brief','sha256')} for k,v in key.items()},indent=2))


def score(root,path,orchard_gate=False):
    key=json.loads((root/'answers.json').read_text())
    predictions=json.loads(path.read_text())
    if set(predictions)!=set(key):
        raise ValueError('Every blind case needs an entry')
    totals=dict(confirmedRepairChoices=0,assessedRepairChoices=0,regionMatches=0,regionCases=0,expected=0,unaided=0,assisted=0,falsePositives=0,falseApprovals=0,cleanAccepted=0,clean=0,
                localized=0,repairSuggested=0,verifiedRepairs=0,seconds=0,cost=0)
    totals["flaggedControls"]=0
    for k,v in key.items():
        p=predictions[k]
        if p['sha256']!=v['sha256'] or hashlib.sha256((root/'blind'/v['file']).read_bytes()).hexdigest()!=v['sha256']:
            raise ValueError('Changed source '+k)
        if not isinstance(p['approve'],bool) or not math.isfinite(float(p['costUsd'])) or float(p['costUsd'])<0:
            raise ValueError('Invalid decision or cost')
        issues=set(v['issues'])
        totals['regionCases']+=int(bool(v.get('region')))
        totals["flaggedControls"]+=int(not issues and bool(p["assisted"]))
        seen=set()
        for stage in ['unaided','assisted']:
            found={r['category'] for r in p[stage]}
            totals[stage]+=len(found&issues)
            if stage=='assisted':
                totals['falsePositives']+=len(found-issues)
                for r in p[stage]:
                    category=r['category']
                    if category not in issues or category in seen:continue
                    seen.add(category)
                    totals['localized']+=int(v['interval'][0]<=r['seconds']<=v['interval'][1])
                    totals['repairSuggested']+=int(bool(r.get('repair')))
                    if r.get('repair') and isinstance(r.get('appropriate'),bool):
                        totals['assessedRepairChoices']+=1
                        totals['confirmedRepairChoices']+=int(r['appropriate'])
                    if v.get('region') and r.get('point'):
                        x,y,u,w=v['region']
                        a,b=r['point']
                        totals['regionMatches']+=int(x<=a<=u and y<=b<=w)
        totals['expected']+=len(issues)
        totals['falseApprovals']+=int(bool(issues) and p['approve'])
        totals['clean']+=int(not issues)
        totals['cleanAccepted']+=int(not issues and p['approve'])
        if p.get('repairProof') and issues:
            proof=p['repairProof']['proof']
            reports=p['repairProof']['reports']
            totals['verifiedRepairs']+=int(
                proof['originalSha256']==v['sha256'] and proof['candidateSha256']==p['repairSha256']
                and len({proof[k] for k in ('originalSha256','candidateSha256','sourceSha256')})==3
                and len(reports)==2 and {r['model'] for r in reports}=={'google/gemini-4-neon','google/gemini-3.8-flash'}
                and len({r['providerRequestId'] for r in reports if r['providerRequestId']})==2
                and all(r['sourceSha256']==proof['sourceSha256'] and r['decision']['verdict']=='pass'
                        and r['decision']['defects']==[] for r in reports))
        totals['cost']+=float(p['costUsd'])
        # A still evidence sheet has no measured playback duration.
        totals['seconds']+=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',root/'blind'/v['file']])) if v['file'].endswith('.mp4') else 0
    totals['costPerMinute']=totals['cost']*60/max(.01,totals['seconds'])
    if orchard_gate:
        cases=sorted(sorted(v["issues"]) for v in key.values())
        expected=[[],[],[],["attachment","lighting"],["geography"],["wardrobe"]]
        expanded=any("group" in v for v in key.values())
        groups={}
        for group in (["original","isolated"] if expanded else ["original"]):
            controls=[k for k,v in key.items() if not v["issues"] and v.get("group","original")==group]
            groups[group]=dict(count=len(controls),accepted=sum(predictions[k]["approve"] and not predictions[k]["assisted"] for k in controls))
        totals["controlGroups"]=groups
        originals=[v for v in key.values() if v.get("group","original")=="original"]
        matched=not expanded or sorted(v["brief"] for v in originals if not v["issues"])==sorted(v["brief"] for v in key.values() if v.get("group")=="isolated")
        totals["passed"]=(cases==([[],[],[]] if expanded else [])+expected and matched
                          and all(g["count"]==3 for g in groups.values()) and len(originals)==6
                          and len({v["sha256"] for v in key.values()})==len(key)
                          and totals["assisted"]==4 and totals["cleanAccepted"]==totals["clean"]
                          and not totals["flaggedControls"] and not totals["falseApprovals"])
    print(json.dumps(totals,indent=2))
    if orchard_gate and not totals["passed"]:
        raise SystemExit(1)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['build','extend','score'])
    p.add_argument('root',type=Path)
    p.add_argument('--original',type=Path)
    p.add_argument('--orchard',type=Path)
    p.add_argument('--mod',type=Path)
    p.add_argument('--orchard-gate',action='store_true')
    p.add_argument('--responses',type=Path)
    p.add_argument('--seed',type=int)
    a=p.parse_args()
    if a.action=='build':make(a.root,a.orchard,a.mod,a.seed)
    elif a.action=="extend":extend(a.root,a.original,a.seed)
    else:score(a.root,a.responses,a.orchard_gate)
