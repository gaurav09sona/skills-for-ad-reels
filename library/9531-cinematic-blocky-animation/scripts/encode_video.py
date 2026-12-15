"""Encode complete 1-based PNG sequence, optionally mix project-local sound cues."""
import argparse,json,shutil,struct,subprocess,sys
from pathlib import Path
from validate_project import validate

def main():
    p=argparse.ArgumentParser(); p.add_argument('manifest',type=Path); p.add_argument('frames',type=Path); p.add_argument('output',type=Path); p.add_argument('--silent',action='store_true'); a=p.parse_args()
    d=json.loads(a.manifest.read_text(encoding='utf-8')); errors,w=validate(d,a.manifest.parent)
    if errors: p.error('; '.join(errors))
    fmt=d['format']; n,fps,width,height=(fmt[k] for k in ('total_frames','fps','width','height')); duration=n/fps
    if not shutil.which('ffmpeg'): p.error('FFmpeg missing')
    if a.output.exists() or a.output.suffix.lower()!='.mp4': p.error('Output must be a new MP4')
    for i in range(1,n+1):
        f=a.frames/f'frame_{i:04d}.png'
        try:
            with f.open('rb') as h: header=h.read(24)
            if len(header)!=24 or header[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',header[16:24])!=(width,height): p.error(f'Invalid PNG/dimensions: {f}')
        except OSError as exc: p.error(str(exc))
    cues=[] if a.silent else d['audio']
    if d['audio_policy']=='sfx' and not a.silent and not cues: p.error('No SFX cues: use --silent only for preview')
    cmd=['ffmpeg','-hide_banner','-v','error','-n','-framerate',str(fps),'-start_number','1','-i',str(a.frames/'frame_%04d.png')]
    filters=[]
    for i,c in enumerate(cues,1):
        file=(a.manifest.parent/c['file']).resolve()
        if not file.is_file(): p.error(f'Missing cue {file}')
        cmd+=['-i',str(file)]; ms=round(c['frame']*1000/fps); filters.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c["gain_db"]}dB,adelay={ms}:all=1,apad,atrim=duration={duration:.9f}[a{i}]')
    if cues:
        filters.append(''.join(f'[a{i}]' for i in range(1,len(cues)+1))+f'amix=inputs={len(cues)}:normalize=0,alimiter=limit=0.9:latency=1,atrim=duration={duration:.9f}[mix]'); cmd+=['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[mix]','-c:a','aac','-b:a','192k']
    else: cmd+=['-map','0:v:0','-an']
    a.output.parent.mkdir(parents=True,exist_ok=True); cmd+=['-frames:v',str(n),'-t',f'{duration:.9f}','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output)]; subprocess.run(cmd,check=True); print(a.output)
if __name__=='__main__': main()
