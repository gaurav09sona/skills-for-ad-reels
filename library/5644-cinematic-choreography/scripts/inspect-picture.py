# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.10,<6"]
# ///
"""Build local evidence from the exact decoded frames. Motion scores prioritize inspection only."""
import argparse
from fractions import Fraction
import hashlib
import html
import json
from pathlib import Path
import subprocess
import cv2
import numpy as np

OPS = ("inspect_motion", "inspect_region", "inspect_contact", "inspect_seam",
       "inspect_change", "inspect_repair", "inspect_stability")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def probe(path):
    streams = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", path]))["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    fps = Fraction(v["avg_frame_rate"])
    if fps != Fraction(v["r_frame_rate"]) or not 0 < fps <= 120:
        raise ValueError("Use a constant frame rate review export")
    n = int(v["nb_frames"])
    if not 1 < n <= 72000 or abs(float(v["duration"])*float(fps) - n) > .5:
        raise ValueError("Unexpected timeline length")
    return n, fps, any(s["codec_type"] == "audio" for s in streams)


def rectangle(box, w, h):
    x, y, a, b = box
    if min(box) < 0 or x+a > 1.00001 or y+b > 1.00001 or min(a*w, b*h) < 4:
        raise ValueError("Expected normalized x,y,width,height inside frame")
    return (int(x*w)//2*2, int(y*h)//2*2, int(a*w)//2*2, int(b*h)//2*2)


def roi(point, size=.44):
    x, y = point
    return [max(0., min(1-size, v-size/2)) for v in (x, y)]+[size, size]


def closest_motion(gray, old, points):
    nxt, ok, _ = cv2.calcOpticalFlowPyrLK(old, gray, points, None)
    back, status, _ = cv2.calcOpticalFlowPyrLK(gray, old, nxt, None)
    good = (ok[:, 0] == 1) & (status[:, 0] == 1) & (np.linalg.norm(back-points, axis=2)[:, 0] < 1.5)
    return nxt, good


def scan(path, count, cuts, contacts):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError("No video")
    rows, traces = [], []
    old = points = None
    for i in range(count):
        ok, image = cap.read()
        if not ok:
            raise ValueError(f"Decode failed at {i}")
        h, w = image.shape[:2]
        gray = cv2.cvtColor(cv2.resize(image, (max(32, round(w*360/max(w,h))),
                                                max(32, round(h*360/max(w,h))))), cv2.COLOR_BGR2GRAY)
        gh, gw = gray.shape
        if old is not None:
            change = cv2.absdiff(gray, old)
            # Align background features for residual flicker and regional changes.
            aligned = old
            features = cv2.goodFeaturesToTrack(old, 120, .015, 6)
            inliers = 0
            if features is not None and len(features) >= 8:
                moved, good = closest_motion(gray, old, features)
                if good.sum() >= 8:
                    m, mask = cv2.estimateAffinePartial2D(features[good], moved[good])
                    if m is not None and mask.sum() >= 8:
                        inliers = int(mask.sum())
                        aligned = cv2.warpAffine(old, m, (gw, gh), borderMode=cv2.BORDER_REPLICATE)
            residual = cv2.absdiff(gray, aligned)
            cells = cv2.resize(residual, (6, 8), interpolation=cv2.INTER_AREA)
            y, x = np.unravel_index(cells.argmax(), cells.shape)
            rows.append(dict(frame=i, change=float(change.mean()), residual=float(residual.mean()),
                             peak=int(cells[y,x]), inliers=inliers, center=[float((x+.5)/6),float((y+.5)/8)],
                             light=float(gray.mean())-float(old.mean())))
        if i in cuts:
            points = None
        if i in contacts:
            pointset = np.array(contacts[i], np.float32).reshape((2,1,2))
            if not np.all((pointset>=0)&(pointset<=1)):
                raise ValueError("Contact point outside picture")
            points = pointset*np.array([gw-1, gh-1],np.float32)
        elif points is not None:
            points, good = closest_motion(gray, old, points)
            if not all(good) or not np.all((points>=0)&(points<[gw,gh])):
                traces.append(dict(frame=i, status="lost · inspect occlusion or re-anchor"))
                points = None
        if points is not None:
            distance = float(np.linalg.norm(points[0]-points[1])/np.hypot(gw,gh))
            traces.append(dict(frame=i, points=(points[:,0]/[gw,gh]).tolist(), gap=distance))
        old = gray
    if cap.read()[0]:
        raise ValueError("Undeclared extra frames")
    cap.release()
    return w,h,rows,traces


def ff(*args):
    subprocess.run(["ffmpeg","-nostdin","-v","error",*map(str,args)],check=True)


def labelled_tile(img, video, sha, frame, rate):
    scale=min(300/img.shape[1],370/img.shape[0])
    tile=cv2.resize(img,(max(1,round(img.shape[1]*scale)),max(1,round(img.shape[0]*scale))))
    canvas=np.zeros((422,300,3),np.uint8)
    left=(300-tile.shape[1])//2
    canvas[:tile.shape[0],left:left+tile.shape[1]]=tile
    labels=[f"{video.stem[:20]}  {sha[:10]}",f"frame {frame}   {frame/rate:.3f}s"]
    for i,label in enumerate(labels):
        cv2.putText(canvas,label,(8,391+i*22),cv2.FONT_HERSHEY_SIMPLEX,.47,(255,255,255),1,cv2.LINE_AA)
    return canvas


def first_look(video, root, before, n, rate):
    indices=[round(i*(n-1)/7) for i in range(8)]
    source=cv2.VideoCapture(str(video))
    tiles=[]
    endpoints=[]
    try:
        for i in indices:
            source.set(cv2.CAP_PROP_POS_FRAMES,i)
            ok,img=source.read()
            if not ok:
                raise ValueError("First look decode failed")
            tiles.append(labelled_tile(img,video,before,i,rate))
            if i in (0,n-1) and len(endpoints)==int(i==n-1):
                scale=min(720/img.shape[1],1280/img.shape[0])
                picture=cv2.resize(img,(max(1,round(img.shape[1]*scale)),max(1,round(img.shape[0]*scale))))
                label=f"{video.stem[:20]} {before[:10]}  f{i}  {i/rate:.3f}s"
                picture=cv2.copyMakeBorder(picture,0,44,0,max(0,600-picture.shape[1]),cv2.BORDER_CONSTANT)
                cv2.putText(picture,label,(10,picture.shape[0]-14),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,255,255),1,cv2.LINE_AA)
                endpoints.append(picture)
    finally:
        source.release()
    sheet=root/"first-look.jpg"
    if digest(video)!=before or not cv2.imwrite(str(sheet),np.vstack([np.hstack(tiles[:4]),np.hstack(tiles[4:])])):
        raise ValueError("Cannot bind first look to original bytes")
    pair=root/"endpoints.jpg"
    if len(endpoints)!=2 or not cv2.imwrite(str(pair),np.hstack(endpoints)):
        raise ValueError("Cannot save entry and exit pair")
    (root/"first-look.json").write_text(json.dumps(dict(endpointsSha256=digest(pair),sourceSha256=before,source=video.name,frames=indices,sheetSha256=digest(sheet)),indent=2))


def build(args):
    video, root = args.video.resolve(), args.output
    before = digest(video)
    n, fps, audio = probe(video)
    rate = float(fps)
    film = json.loads(args.film.read_text()) if args.film else {}
    if "film" in film:
        if film.get("exportSha256") and before != film["exportSha256"]:
            raise ValueError("Review manifest does not match export")
        film = film["film"]
    cuts, jobs, calls = set(args.seam), [], []
    anchors, bounds = [], []
    cursor=0
    for shot in film.get("shots",[]):
        start=cursor
        cursor+=shot["frames"]

        if start:
            cuts.add(start)
        bounds.append((start,cursor))
        for cue in shot["cues"]:
            calls.append({"shot":shot["id"],"frame":start+cue["frame"]})
        for check in shot.get("relationships",[]):
            if "contactPoints" in check:
                anchors.append((start+check.get("start",0),check["contactPoints"]))
            if "region" in check:
                jobs.append(("inspect_region",start+check.get("start",0),start+1+check.get("end",shot["frames"]-1),check["region"]))
    if film and (cursor!=n or film.get("fps")!=fps):
        raise ValueError("Film does not match source frame count and timebase")
    if not bounds:
        markers=[0,*sorted(cuts),n]
        bounds=list(zip(markers,markers[1:]))
    if any(c<=0 or c>=n for c in cuts):
        raise ValueError("Invalid seam frame")
    contacts={int(p[0]):p[1:] for p in args.contact}
    if any(i<0 or i>=n or i!=p[0] for i,p in zip(contacts,args.contact)) or len(contacts)!=len(args.contact):
        raise ValueError("Invalid contact start frame")
    if args.operation=="inspect_repair" and not args.original:
        raise ValueError("Supply --original")
    if args.operation=="inspect_contact" and not contacts and not anchors:
        raise ValueError("Supply --contact FRAME X Y TARGET_X TARGET_Y")
    if args.operation=="inspect_seam" and not cuts:
        raise ValueError("Supply --seam FRAME or --film")
    for i,points in anchors:
        if i not in contacts:
            contacts[i]=points
        else:
            # Multiple relationships may start together. Keep a full interval crop for each.
            stop=next(end for first,end in bounds if first<=i<end)
            jobs.append(("inspect_contact",i,stop,roi(np.mean(np.array(points).reshape(2,2),axis=0),.65)))
    root.mkdir(parents=True,exist_ok=False)
    first_look(video,root,before,n,rate)
    w,h,rows,tracks=scan(video,n,cuts,contacts)
    ff("-i",video,"-map","0:v:0","-map","0:a?","-c","copy","-movflags","+faststart",root/"playback.mp4")
    packet=dict(sourceSha256=before,frames=n,fps=str(fps),audio=audio,measurements=rows,contacts=tracks,
                limitation="Feature tracking and residuals are inspection hints. Occlusion or camera motion can invalidate them.")
    for first,last in bounds:
        # Inspect both slow changes and sudden local changes, excluding known cuts.
        metrics=[r for r in rows if first<r["frame"]<last and r["frame"] not in cuts]
        if not metrics:
            continue
        for kind,key in (("inspect_motion","change"),("inspect_change","peak"),("inspect_stability","residual")):
            peak=max(metrics,key=lambda r:r[key])
            i=peak["frame"]
            jobs.append((kind,max(first,i-round(rate*.5)),min(last,i+round(rate*.5)+1),
                         None if kind=="inspect_motion" else roi(peak["center"])))
        if args.operation in ("all","inspect_region"):
            # Fixed tiles ensure a small, static error need not win a motion score.
            for center in ((.28,.24),(.72,.24),(.28,.74),(.72,.74)):
                jobs.append(("inspect_region",first,last,roi(center,.56)))
    for box in args.region:
        jobs.append(("inspect_region",0,n,box))
    for i in sorted(cuts):
        jobs.append(("inspect_seam",max(0,i-round(rate*.5)),min(n,i+round(rate*.5)),None))
    for start,points in contacts.items():
        track=[p for p in tracks if start<=p["frame"]<min([n]+[v for v in cuts|set(contacts) if v>start])]
        cloud=np.array([p["points"] for p in track if "points" in p]).reshape(-1,2)
        size=min(1.,max(.38,float(np.ptp(cloud,axis=0).max())+.2))
        jobs.append(("inspect_contact",start,min(n,track[-1]["frame"]+1),roi((cloud.min(0)+cloud.max(0))/2,size)))
    if args.mask:
        mask=cv2.VideoCapture(str(args.mask))
        if not mask.isOpened() or abs(mask.get(cv2.CAP_PROP_FPS)-rate)>.001:
            raise ValueError('Use an aligned one-object mask video at source fps')
        track=[]
        for i in range(n):
            ok,img=mask.read()
            if not ok or img.shape[:2]!=(h,w):
                raise ValueError('Mask dimensions or duration differ')
            pts=cv2.findNonZero(cv2.threshold(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),127,255,cv2.THRESH_BINARY)[1])
            track.append(None if pts is None else cv2.boundingRect(pts))
        if mask.read()[0]:
            raise ValueError('Mask has extra frames')
        mask.release()
        packet['mask']={'sha256':digest(args.mask),'bounds':track}
        for first,last in bounds:
            visible=[r for r in track[first:last] if r]
            if not visible:
                continue
            x=max(0,min(r[0] for r in visible)-12)
            y=max(0,min(r[1] for r in visible)-12)
            right=min(w,max(r[0]+r[2] for r in visible)+12)
            bottom=min(h,max(r[1]+r[3] for r in visible)+12)
            jobs.append(('inspect_region',first,last,[x/w,y/h,(right-x)/w,(bottom-y)/h]))
    if args.guides:
        guides=json.loads(args.guides.read_text())
        if len(guides["frames"])!=n or guides["fps"]!=fps:
            raise ValueError("Guide timebase mismatch")
        for i in range(0,n,max(1,round(rate*2))):
            points=[p for f in guides["frames"][i:i+round(rate*2)] for segment in f["bones"] for p in segment if all(0<=x<=1 for x in p)]
            if points:
                jobs.append(("inspect_region",i,min(n,i+round(rate*2)),roi(np.mean(points,axis=0),.65)))
        packet["guidesSha256"]=digest(args.guides)
    cards=[]
    for kind,start,end,box in jobs:
        if args.operation not in ("all",kind):
            continue
        if not 0<=start<end<=n:
            raise ValueError("Inspection outside timeline")
        filters=[f"trim=start_frame={start}:end_frame={end}","setpts=PTS-STARTPTS"]
        if box:
            x,y,bw,bh=rectangle(box,w,h)
            filters.append(f"crop={bw}:{bh}:{x}:{y}")
        filename=f"{len(cards):03d}-{kind}.mp4"
        ff("-i",video,"-an","-vf",",".join(filters),"-c:v","libx264","-crf",15,"-preset","veryfast","-pix_fmt","yuv420p",root/filename)
        cards.append(dict(kind=kind,file=filename,start=start,endExclusive=end,box=box,sha256=digest(root/filename)))
    for card in cards:
        if card['kind']!='inspect_contact':
            continue
        # Keep exact source indices on a strip for agents without a video player.
        source=cv2.VideoCapture(str(root/card['file']))
        count=card['endExclusive']-card['start']
        sample=sorted(set(int(v) for v in np.linspace(0,count-1,8)))
        strip=[]
        for i in sample:
            source.set(cv2.CAP_PROP_POS_FRAMES,i)
            ok,img=source.read()
            if not ok:
                raise ValueError('Contact strip decode failed')
            strip.append(labelled_tile(img,video,before,card["start"]+i,rate))
        source.release()
        while len(strip)<8:
            strip.append(np.zeros_like(strip[0]))
        card['strip']=card['file'].replace('.mp4','.jpg')
        card['stripFrames']=[card['start']+i for i in sample]
        if not cv2.imwrite(str(root/card['strip']),np.vstack([np.hstack(strip[:4]),np.hstack(strip[4:])])):
            raise ValueError('Cannot write contact strip')
    if args.original and args.operation in ("all","inspect_repair"):
        subprocess.run([__import__("sys").executable,Path(__file__).with_name("visual-proof.py"),
                        args.original,video,root/"repair"],check=True)
        cards.append(dict(kind="inspect_repair",file="repair/comparison.mp4",start=0,endExclusive=n,sha256=digest(root/"repair/comparison.mp4")))
    if digest(video)!=before:
        raise ValueError("Source changed while decoding")
    # Adjacent source frames make small match cuts and jump discontinuities legible.
    for i in sorted(cuts):
        ff('-i',video,'-vf',f'trim=start_frame={i-1}:end_frame={i+1},scale=400:-2,tile=2x1','-frames:v',1,root/f'seam-{i}.jpg')
    packet.update(cards=cards,cues=calls,seams=sorted(cuts))
    (root/"inspection.json").write_text(json.dumps(packet,indent=2))
    links="".join(f'<section><h2>{c["kind"].replace("_"," ")} · frames {c["start"]}–{c["endExclusive"]-1}</h2><video controls loop muted preload="none" src="{c["file"]}"></video></section>' for c in cards)
    links+=''.join(f'<section><h2>Outgoing and incoming · {i}</h2><img style="width:100%" alt="Adjacent cut frames" src="seam-{i}.jpg"></section>' for i in sorted(cuts))
    links+=''.join(f'<section><h2>Contact at source frames</h2><a href="{c["strip"]}"><img style="width:100%" alt="Contact frames" src="{c["strip"]}"></a></section>' for c in cards if "strip" in c)
    cues=" ".join(f'<button data-frame="{c["frame"]}">{html.escape(c["shot"])} · {c["frame"]}</button>' for c in calls)
    (root/"index.html").write_text(f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Picture review</title><style>body{{margin:4vw;background:#141618;color:#eee;font:16px system-ui}}video{{width:100%;max-height:60vh;background:black}}main{{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr))}}h2{{font-size:16px}}button{{padding:.65em;margin:.25em}}</style>
<h1>{html.escape(video.name)} · {before[:10]}</h1><p>Watch once at speed</p><video controls id="source" src="playback.mp4"></video>
<details><summary>Inspect motion, contact and seams</summary><p>Check sound and action together on the original above. Detail loops are silent. Measurements indicate where to inspect, not a verdict.</p>{cues}
<p><button data-rate="1">Normal speed</button><button data-rate=".25">Quarter speed</button> <a href="inspection.json">Frame data</a></p><img src="first-look.jpg" alt="Source frame samples" style="width:100%"><p><a href="endpoints.jpg">Compare entry and exit at large size</a></p><main>{links}</main></details>
<script>document.querySelectorAll('main video').forEach(v=>v.defaultPlaybackRate=.25);
document.addEventListener('click',e=>{{const d=e.target.dataset;if(d.rate)document.querySelectorAll('main video').forEach(v=>v.playbackRate=+d.rate);if(d.frame){{const v=document.querySelector('#source');v.currentTime=Math.max(0,+d.frame/{rate}-.35);v.play()}}}})</script>""")
    print(len(cards),"inspections",before)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--operation",choices=("all",*OPS),default="all")
    p.add_argument("--film",type=Path)
    p.add_argument("--original",type=Path)
    p.add_argument("--seam",type=int,action="append",default=[])
    p.add_argument("--region",type=float,nargs=4,action="append",default=[])
    p.add_argument("--contact",type=float,nargs=5,action="append",default=[])
    p.add_argument("--guides",type=Path)
    p.add_argument("--mask",type=Path)
    build(p.parse_args())
