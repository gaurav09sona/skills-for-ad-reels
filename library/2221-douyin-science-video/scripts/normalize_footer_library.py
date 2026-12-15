"""Register real generated poses without per-pose scaling or synthetic motion."""
from pathlib import Path
import json, math
import numpy as np
import cv2
from PIL import Image
import argparse
_parser=argparse.ArgumentParser(add_help=False);_parser.add_argument('--story',type=Path);_args,_remaining=_parser.parse_known_args()
ROOT=(_args.story or Path.cwd()).resolve();BASE=ROOT/'assets/footer-ip';LP=BASE/'library.json'

def cells(path,rows,cols):
    im=Image.open(path).convert('RGBA');pixels=np.array(im);alpha=pixels[:,:,3]
    _,labels,stats,centers=cv2.connectedComponentsWithStats((alpha>32).astype('uint8'),8)
    objects={}
    for k in range(1,len(stats)):
        bx,by,bw,bh,area=stats[k]
        if area<1000:continue
        cx,cy=centers[k];row=min(rows-1,int(cy/(im.height/rows)));col=min(cols-1,int(cx/(im.width/cols)))
        key=(row,col)
        if key in objects and objects[key][4]>area:continue
        objects[key]=(bx,by,bw,bh,area)
    result=[]
    for row in range(rows):
        for col in range(cols):
            if (row,col) not in objects:raise ValueError((str(path),row,col,'missing complete pose'))
            bx,by,bw,bh,area=objects[row,col]
            if bx<=0 or by<=0 or bx+bw>=im.width or by+bh>=im.height:raise ValueError((str(path),row,col,'visible character touches sheet edge'))
            # Crop the full real connected actor, including a slight crossing of a
            # nominal grid boundary. Do not clip a limb to an arbitrary grid line.
            box=(max(0,bx-3),max(0,by-3),min(im.width,bx+bw+3),min(im.height,by+bh+3))
            result.append(im.crop(box))
    return result

def normalize(m,lib):
    poses=[];sources=[]
    for spec in m['sourceSheets']:
        source=BASE/spec['file']
        if not source.exists():return False
        sources.append((spec,cells(source,spec['rows'],spec['columns'])))
    for _,group in sources:poses.extend(group)
    # A sheet's neutral first pose fixes the single scale for the whole action.
    # Seated poses retain head/body size; they are not stretched to standing height.
    first=poses[0]
    if m['entryPose']=='seated':
        # Master sitting has its full head/body; compare neutral head envelope
        # at the same canonical width as the confirmed idle, without stretching.
        neutral=Image.open(BASE/'frames/idle/00.png').convert('RGBA');nb=neutral.getchannel('A').getbbox()
        factor=(nb[2]-nb[0])/first.width
    else:factor=440/first.height
    normalized=[]
    anchor_y=max(472,max(round(p.height*factor) for p in poses)+24)
    for i,pose in enumerate(poses):
        size=(round(pose.width*factor),round(pose.height*factor))
        if size[0]>354 or size[1]>463:raise ValueError((m['id'],i,size,'action exceeds fixed body scale envelope'))
        pose=pose.resize(size,Image.Resampling.LANCZOS)
        canvas=Image.new('RGBA',(512,512));canvas.alpha_composite(pose,(round(256-size[0]/2),anchor_y-size[1]))
        b=canvas.getchannel('A').getbbox();assert b[0]>=24 and b[1]>=24 and b[2]<=488 and b[3]<=488
        normalized.append(canvas)
    duration=m['durationFrames'];count=len(poses)
    assert duration>=count
    if m['category'] not in ('transition','body') and count==9:
        base=max(2,duration//12);allocated=[base]*count;allocated[4]+=duration-sum(allocated)
    else:
        allocated=[duration//count+(n<duration%count) for n in range(count)]
    frames=[];offset=0
    for spec,group in sources:
        rows,cols=spec['rows'],spec['columns'];sheet=Image.new('RGBA',(32+cols*512+(cols-1)*16,32+rows*512+(rows-1)*16));mask=Image.new('L',sheet.size);metadata=[]
        for k in range(len(group)):
            n=offset+k;frame=normalized[n];path=BASE/'frames'/m['id']/f'{n:02d}.png';path.parent.mkdir(parents=True,exist_ok=True);frame.save(path)
            row,col=divmod(k,cols);x,y=16+col*528,16+row*528;sheet.alpha_composite(frame,(x,y));alpha=frame.getchannel('A').point(lambda v:255 if v else 0);mask.paste(alpha,(x,y))
            mp=BASE/'masks'/m['id']/f'{n:02d}.png';mp.parent.mkdir(parents=True,exist_ok=True);alpha.save(mp)
            frames.append({'file':str(path.relative_to(BASE)),'durationFrames':allocated[n],'footAnchorPx':[256,anchor_y],'alphaBounds':list(frame.getchannel('A').getbbox())})
            metadata.append({'row':row,'column':col,'cropRect':[x,y,512,512],'outputFile':str(path.relative_to(BASE)),'outputMaskFile':str(mp.relative_to(BASE))})
        dest=BASE/'sheets'/f'{spec["id"]}.png';sheet.save(dest);maskfile=dest.with_name(dest.stem+'-content-mask.png');mask.save(maskfile)
        lib['sourceAssets'][spec['id']]={'file':str(dest.relative_to(BASE)),'originalFile':spec['file'],'rows':rows,'columns':cols,'size':list(sheet.size),'outerPaddingPx':16,'gutterPx':16,'cellSafeInsetPx':24,'contentMaskFile':str(maskfile.relative_to(BASE)),'cells':metadata}
        offset+=len(group)
    m['frames']=frames;m['bodyScaleFactor']=factor
    max_width=max(Image.open(BASE/f['file']).getchannel('A').getbbox()[2]-Image.open(BASE/f['file']).getchannel('A').getbbox()[0] for motion in lib['motions'] for f in motion.get('frames',[]))
    display_size=round(512*min(300/440,240/max_width))
    while True:
        max_rendered=0
        for motion in lib['motions']:
            for f in motion.get('frames',[]):
                resized=Image.open(BASE/f['file']).resize((display_size,display_size),Image.Resampling.LANCZOS)
                bbox=resized.getchannel('A').getbbox();max_rendered=max(max_rendered,bbox[2]-bbox[0])
        if max_rendered<=240:break
        display_size-=1
    lib['displayScale']=display_size/512;lib['layout']['displayHeightPx']=440*lib['displayScale']
    if m['id']=='small-hop':m['trajectory']={'units':'display-px','keyframes':[[0,0,0],[8,0,0],[21,0,-60],[34,0,0],[41,0,0]]}
    return True

if __name__=='__main__':
    import sys
    lib=json.loads(LP.read_text());done=[];missing=[]
    for m in lib['motions']:
        if m.get('reused') or m.get('frames'):continue
        if _remaining and m['id'] not in _remaining:continue
        try:
            if normalize(m,lib):
                done.append(m['id']);LP.write_text(json.dumps(lib,ensure_ascii=False,indent=2)+'\n')
            else:missing.append(m['id'])
        except ValueError as error:
            print(str(error));missing.append(m['id'])
    LP.write_text(json.dumps(lib,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'normalized':done,'awaitingSources':missing},ensure_ascii=False))
