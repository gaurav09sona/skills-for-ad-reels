#!/usr/bin/env python3
"""Automatic media QC: stream/duration/audio checks plus black/freeze/silence diagnostics."""
from __future__ import annotations
import argparse, json, os, re, shutil, subprocess, wave
from pathlib import Path
import numpy as np

def run(args):
    return subprocess.run(args,capture_output=True,text=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--video',required=True);ap.add_argument('--project');ap.add_argument('--report',required=True);ap.add_argument('--black-min-duration',type=float,default=.25);ap.add_argument('--freeze-min-duration',type=float,default=.7);a=ap.parse_args()
    video=Path(a.video).resolve();out=Path(a.report).resolve();issues=[];warnings=[]
    if not video.is_file() or video.stat().st_size<12000: issues.append('Video missing or unexpectedly small')
    ffprobe=shutil.which(os.getenv('FFPROBE_BIN','ffprobe')) or os.getenv('FFPROBE_BIN','ffprobe')
    ffmpeg=shutil.which(os.getenv('FFMPEG_BIN','ffmpeg')) or os.getenv('FFMPEG_BIN','ffmpeg')
    probe={}
    if video.is_file():
        p=run([ffprobe,'-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels','-show_entries','format=duration,size','-of','json',str(video)])
        if p.returncode: issues.append('ffprobe could not decode final video')
        else: probe=json.loads(p.stdout)
    streams=probe.get('streams',[]);v=next((x for x in streams if x.get('codec_type')=='video'),None);aud=next((x for x in streams if x.get('codec_type')=='audio'),None)
    if not v: issues.append('Final MP4 has no video stream')
    if not aud: issues.append('Final MP4 has no audio stream')
    duration=float(probe.get('format',{}).get('duration',0) or 0)
    project={}
    if a.project:
        project=json.loads(Path(a.project).read_text(encoding='utf-8'));expected=float(project.get('production',{}).get('targetDurationSeconds',0) or 0)
        if expected and abs(duration-expected)>max(.15,expected*.005): issues.append(f'Duration mismatch: final {duration:.3f}s vs expected {expected:.3f}s')
    diagnostics={'blackFrames':[],'frozenSpans':[],'silenceSpans':[]}
    if video.is_file():
        p=run([ffmpeg,'-hide_banner','-i',str(video),'-vf',f'blackdetect=d={a.black_min_duration}:pix_th=0.10','-an','-f','null','-'])
        diagnostics['blackFrames']=[{'start':float(x),'end':float(y),'duration':float(z)} for x,y,z in re.findall(r'black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)',p.stderr)]
        p=run([ffmpeg,'-hide_banner','-i',str(video),'-vf',f'freezedetect=n=-50dB:d={a.freeze_min_duration}','-an','-f','null','-'])
        diagnostics['frozenSpans']=[{'start':float(x),'end':float(y)} for x,y in re.findall(r'freeze_start:([0-9.]+).*?freeze_end:([0-9.]+)',p.stderr)]
        p=run([ffmpeg,'-hide_banner','-i',str(video),'-af','silencedetect=noise=-42dB:d=0.5','-vn','-f','null','-'])
        diagnostics['silenceSpans']=[{'start':float(x),'end':float(y)} for x,y in re.findall(r'silence_start:([0-9.]+).*?silence_end:([0-9.]+)',p.stderr)]
    if diagnostics['blackFrames']: warnings.append('Black-frame intervals detected; review whether they are intentional transitions.')
    if diagnostics['frozenSpans']: warnings.append('Frozen-frame intervals detected; review intentional holds versus rendering stalls.')
    if diagnostics['silenceSpans']: warnings.append('Audio silence intervals detected; check dialogue/music arrangement and intended pauses.')
    # Confirm separate stems are actually present and non-silent; this is stronger than an MP4 audio-stream check.
    stem_stats={}
    if a.project:
        ad=Path(a.project).resolve().parent/'audio'
        for name in ['voice_track.wav','music_track.wav','sfx_track.wav','audio_master.wav']:
            path=ad/name
            if not path.exists():
                if name in ('audio_master.wav',): issues.append(f'Missing required stem: {name}')
                else: warnings.append(f'Optional stem not found: {name}')
                continue
            try:
                with wave.open(str(path),'rb') as w:
                    count=w.getnframes();rate=w.getframerate();width=w.getsampwidth();raw=w.readframes(count)
                if width==2:
                    x=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768.0
                    rms=float(np.sqrt(np.mean(x*x))) if x.size else 0.0
                    peak=float(np.max(np.abs(x))) if x.size else 0.0
                    stem_stats[name]={'durationSeconds':round(count/rate,3),'rms':round(rms,6),'peak':round(peak,6),'bytes':path.stat().st_size}
                    if name in ('voice_track.wav','audio_master.wav') and rms<.0015: issues.append(f'{name} is effectively silent')
            except Exception as exc: issues.append(f'Cannot inspect {name}: {exc}')
    result={'status':'failed' if issues else ('passed-with-review-warnings' if warnings else 'passed'),'video':str(video),'durationSeconds':duration,'videoStream':v,'audioStream':aud,'stems':stem_stats,'diagnostics':diagnostics,'issues':issues,'warnings':warnings}
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(result,indent=2,ensure_ascii=False));raise SystemExit(2 if issues else 0)
if __name__=='__main__': main()
