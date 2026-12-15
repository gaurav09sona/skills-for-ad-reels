"""Encode consecutive numbered straight-alpha PNGs and verify decoded ProRes 4444."""
import argparse
import io
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path
from PIL import Image, ImageChops

def executable(name, folder):
    if folder:
        return str(folder/(name+(".exe" if os.name=="nt" else "")))
    value=shutil.which(name)
    if value:
        return value
    for start in (Path.cwd(),Path(__file__).resolve().parent):
        for p in [start,*start.parents]:
            file=p/"node_modules"/"@remotion"/"compositor-win32-x64-msvc"/(name+".exe")
            if file.is_file():
                return str(file)
    raise SystemExit(f"Supply --bin with a folder containing ffmpeg and ffprobe ({name} missing)")

def sequence(folder, expected):
    files=sorted(p for p in folder.iterdir() if p.suffix.lower()==".png")
    if not files or (expected is not None and len(files)!=expected):
        raise ValueError(f"Found {len(files)} PNGs, expected {expected or 'a numbered sequence'}")
    first=files[0]
    match=re.fullmatch(r"(.*?)([0-9]+)",first.stem)
    if not match or "%" in str(first):
        raise ValueError("Use consecutive zero-padded names such as 000001.png without percent signs")
    prefix,num=match.groups()
    start=int(num)
    with Image.open(first) as im:
        size=im.size
    if size[0]!=size[1]:
        raise ValueError("Expected square frames")
    for i,p in enumerate(files,start):
        if p.name!=prefix+str(i).zfill(len(num))+first.suffix:
            raise ValueError(f"Gap or inconsistent filename at {p.name}")
        with Image.open(p) as im:
            if im.mode!="RGBA" or im.size!=size or im.format!="PNG":
                raise ValueError(f"Expected {size} RGBA PNG at {p}")
    return files,folder/(prefix+f"%0{len(num)}d"+first.suffix),start,size

def get_png(pipe):
    sig=pipe.read(8)
    if not sig:
        return None
    if sig!=b"\x89PNG\r\n\x1a\n":
        raise ValueError("Corrupt decoded PNG signature")
    data=bytearray(sig)
    while True:
        header=pipe.read(8)
        if len(header)!=8:raise ValueError("Truncated frame")
        size=struct.unpack(">I",header[:4])[0]
        data.extend(header)
        data.extend(pipe.read(size+4))
        if header[4:]==b"IEND":
            return Image.open(io.BytesIO(data))

def on_color(frame,color):
    bg=Image.new("RGB",frame.size,color)
    bg.paste(frame,mask=frame.getchannel("A"))
    return bg

def check(ff,probe,clip,files,size,fps,preview,allow_edges,clear_ends):
    info=json.loads(subprocess.check_output([probe,"-v","error","-show_streams","-of","json",str(clip)]))
    if any(s.get("codec_type") == "audio" for s in info["streams"]):
        raise ValueError("Unexpected audio track in silent master")
    stream=info["streams"][0]
    if not (stream["codec_name"]=="prores" and stream["codec_tag_string"]=="ap4h"
            and stream["pix_fmt"].startswith("yuva444p") and (stream["width"],stream["height"])==size
            and Fraction(stream["avg_frame_rate"])==fps and int(stream["nb_frames"])==len(files)
            and abs(float(stream["duration"])-float(len(files)/fps))<.001):
        raise ValueError(f"Unexpected stream parameters {stream}")
    proof=Image.new("RGB",(5*288,2*288))
    samples=[round(t*(len(files)-1)) for t in (.1,.25,.45,.65,.88)]
    max_error=0
    mixed=partial=empty=0
    edges=[]
    animated=[]
    cmd=[ff,"-v","error","-xerror","-i",str(clip),"-map","0:v:0","-vf",
         "scale=in_color_matrix=bt709:in_range=tv,format=rgba","-c:v","png","-f","image2pipe","pipe:1"]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as process:
        try:
            for i,p in enumerate(files):
                frame=get_png(process.stdout)
                if frame is None:raise ValueError("Missing decoded frame")
                alpha=frame.getchannel("A")
                with Image.open(p) as im:
                    err=ImageChops.difference(alpha,im.getchannel("A")).getextrema()[1]
                if err>3:raise ValueError(f"Alpha error {err}/255 at {p.name}")
                max_error=max(err,max_error)
                lo,hi=alpha.getextrema()
                if clear_ends and i in (0,len(files)-1) and hi>0:
                    raise ValueError(f"Expected a transparent endpoint at {p.name}, peak alpha {hi}/255")
                if hi<=1:empty+=1
                if lo<=2 and hi>2:mixed+=1
                if sum(alpha.histogram()[3:253]):partial+=1
                if not allow_edges and hi>8:
                    box=alpha.point([0]*9+[255]*247).getbbox()
                    if 0 in box[:2] or size[0] in box[2:]:edges.append(p.name)
                if i in samples:
                    thumb=frame.resize((288,288),Image.Resampling.LANCZOS)
                    for j,idx in enumerate(samples):
                        if idx==i:
                            for row,c in enumerate(("#17213A","#F8F7EF")):
                                proof.paste(on_color(thumb,c),(288*j,288*row))
                if preview and i%max(1,round(float(fps)/15))==0:
                    thumb=frame.resize((360,360),Image.Resampling.LANCZOS)
                    animated.append(on_color(thumb,"#17213A"))
            if get_png(process.stdout) is not None:raise ValueError("Unexpected extra frame")
        except BaseException:
            process.kill()
            raise
        if process.wait():raise ValueError("Decode failed")
    if mixed==0:raise ValueError("No frame combines clear alpha and visible artwork")
    if edges:raise ValueError(f"Possible clipping on {len(edges)} frames, starting at {edges[0]}. Review before using --allow-edges.")
    report={k:stream[k] for k in ("codec_name","codec_tag_string","pix_fmt","width","height","avg_frame_rate","duration","nb_frames")}
    report.update(audio_streams=0,mixed_frames=mixed,empty_frames=empty,soft_alpha_frames=partial,max_alpha_error_8bit=max_error,
                  clear_ends_checked=clear_ends,edge_check="waived" if allow_edges else "pass")
    return proof,report,animated

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder",type=Path)
    ap.add_argument("mov",type=Path)
    ap.add_argument("--fps",type=Fraction,default=Fraction(30))
    ap.add_argument("--frames",type=int)
    ap.add_argument("--bin",type=Path,help="Folder containing FFmpeg and FFprobe")
    ap.add_argument("--preview",action="store_true",help="Also create a dark-background GIF for short clips")
    ap.add_argument("--allow-edges",action="store_true",help="For deliberately full-bleed artwork only")
    ap.add_argument("--clear-ends",action="store_true",help="Require first and last frames to be fully transparent for pop animations")
    a=ap.parse_args()
    if a.fps<=0 or a.mov.suffix.lower()!=".mov":ap.error("Use a positive fps and a .mov destination")
    target=a.mov.resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    products=[target,target.with_suffix(".proof.png"),target.with_suffix(".alpha.json")]
    if a.preview:products.append(target.with_suffix(".preview.gif"))
    if any(p.exists() for p in products): ap.error("Choose a fresh asset name")
    ff=executable("ffmpeg",a.bin);probe=executable("ffprobe",a.bin)
    files,pattern,start,size=sequence(a.folder.resolve(),a.frames)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        dest=[Path(temp)/p.name for p in products]
        subprocess.run([ff,"-v","error","-xerror","-n","-framerate",str(a.fps),"-start_number",str(start),
            "-i",str(pattern),"-frames:v",str(len(files)),"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le",
            "-color_primaries","bt709","-color_trc","iec61966-2-1","-colorspace","bt709","-color_range","tv",
            "-c:v","prores_ks","-profile:v","4","-alpha_bits","16","-an",str(dest[0])],check=True)
        proof,report,animated=check(ff,probe,dest[0],files,size,a.fps,a.preview,a.allow_edges,a.clear_ends)
        proof.save(dest[1])
        dest[2].write_text(json.dumps(report,indent=2),encoding="utf-8")
        if animated:
            animated[0].save(dest[3],save_all=True,append_images=animated[1:],loop=0,
                             duration=round(float(len(files)/a.fps)*1000/len(animated)))
        for source,final in zip(dest,products):
            source.rename(final)
        print(target,json.dumps(report))

if __name__=="__main__":
    main()

