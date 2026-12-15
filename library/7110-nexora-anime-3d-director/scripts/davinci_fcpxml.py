#!/usr/bin/env python3
"""Export a DaVinci Resolve-friendly FCPXML timeline with video and separated audio stems."""
from __future__ import annotations
import argparse, json, os, subprocess, xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote

def secs(value: float, fps: int) -> str:
    # Frame-aligned rational time avoids floating-point timestamp drift in FCPXML.
    frames = max(0, round(value * fps))
    return f"{frames}/{fps}s"

def file_uri(path: Path) -> str:
    return path.resolve().as_uri()

def probe_duration(path: Path) -> float:
    p=subprocess.run([os.getenv('FFPROBE_BIN','ffprobe'),'-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)],capture_output=True,text=True)
    if p.returncode: raise RuntimeError(f'ffprobe failed for {path}: {p.stderr[-600:]}')
    return float(p.stdout.strip())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project',required=True);ap.add_argument('--video',required=True);ap.add_argument('--output',required=True);ap.add_argument('--fps',type=int)
    a=ap.parse_args();project_path=Path(a.project).resolve();project=json.loads(project_path.read_text(encoding='utf-8'))
    video=Path(a.video).resolve()
    if not video.is_file(): raise SystemExit(f'Video not found: {video}')
    fps=a.fps or int(project.get('production',{}).get('fps',30));duration=probe_duration(video)
    width=int(project.get('production',{}).get('width',1920));height=int(project.get('production',{}).get('height',1080))
    root_dir=project_path.parent;audio_dir=root_dir/'audio'
    assets=[('r2',video,'NEXORA Video','video')]
    for ident,name,label,role in [('r3','voice_track.wav','Dialogue','dialogue'),('r4','music_track.wav','Background Music','music'),('r5','sfx_track.wav','Sound Effects','effects')]:
        path=audio_dir/name
        if path.exists() and path.stat().st_size>1024: assets.append((ident,path,label,'audio'))
    fcpxml=ET.Element('fcpxml',{'version':'1.10'})
    resources=ET.SubElement(fcpxml,'resources')
    ET.SubElement(resources,'format',{'id':'r1','name':f'NEXORA {width}x{height} {fps}p','frameDuration':f'1/{fps}s','width':str(width),'height':str(height)})
    for ident,path,label,kind in assets:
        attrs={'id':ident,'name':label,'src':file_uri(path),'start':'0s','duration':secs(min(duration,probe_duration(path)),fps)}
        if kind=='video': attrs.update({'hasVideo':'1','hasAudio':'1','format':'r1'})
        else: attrs.update({'hasAudio':'1','audioSources':'1','audioChannels':'2'})
        ET.SubElement(resources,'asset',attrs)
    library=ET.SubElement(fcpxml,'library');event=ET.SubElement(library,'event',{'name':'NEXORA'});proj=ET.SubElement(event,'project',{'name':project.get('title','NEXORA Project')})
    sequence=ET.SubElement(proj,'sequence',{'format':'r1','duration':secs(duration,fps),'tcStart':'0s','tcFormat':'NDF','audioLayout':'stereo','audioRate':'48k'})
    spine=ET.SubElement(sequence,'spine')
    video_clip=ET.SubElement(spine,'asset-clip',{'name':'NEXORA Picture','ref':'r2','offset':'0s','start':'0s','duration':secs(duration,fps),'tcFormat':'NDF'})
    # Mute embedded mixed audio, then place the original stems on separate lanes for editorial control.
    ET.SubElement(video_clip,'adjust-volume',{'amount':'-96dB'})
    lane=1
    role_map={'r3':'dialogue.dialogue','r4':'music.music','r5':'effects.effects'}
    for ident,path,label,kind in assets[1:]:
        track_duration=min(duration,probe_duration(path))
        clip=ET.SubElement(spine,'asset-clip',{'name':label,'ref':ident,'offset':'0s','start':'0s','duration':secs(track_duration,fps),'lane':str(lane),'audioRole':role_map.get(ident,'dialogue.dialogue')})
        ET.SubElement(clip,'adjust-volume',{'amount':'0dB'})
        lane+=1
    out=Path(a.output).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    ET.indent(fcpxml,space='  ');ET.ElementTree(fcpxml).write(out,encoding='utf-8',xml_declaration=True)
    # Re-open to ensure the XML is structurally valid before delivery.
    ET.parse(out)
    report={'status':'fcpxml-exported','timeline':str(out),'video':str(video),'audioStems':[str(x[1]) for x in assets[1:]],'durationSeconds':round(duration,3),'fps':fps,'resolution':f'{width}x{height}','note':'Import the FCPXML into DaVinci Resolve. The Resolve application itself is not controlled by this exporter; verify track layout and relink media if prompted.'}
    out.with_suffix('.report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
