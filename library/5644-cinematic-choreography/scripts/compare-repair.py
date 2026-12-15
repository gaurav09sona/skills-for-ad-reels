"""Make a neutral sequential audiovisual pair and a private order key. Never upload the key."""
import argparse, hashlib, json, runpy, secrets, subprocess
from pathlib import Path
from fractions import Fraction

def build(source, folder, out, handles=None):
    helpers=runpy.run_path(str(Path(__file__).with_name('repair-cut.py')))
    digest,pcm,spec=[helpers[k] for k in ('digest','pcm','spec')]
    receipt=json.loads((folder/'receipt.json').read_text())
    candidate=folder/'candidate.mp4'
    files=[source,candidate]
    if [digest(f) for f in files]!=[receipt['sourceSha256'],receipt['candidateSha256']]:
        raise ValueError('Pair differs from repair receipt')
    shape=receipt['shape']
    if any(spec(f)!=shape or pcm(f)!=receipt['audioSha256'] for f in files):
        raise ValueError('Changed timing or soundtrack')
    width,height,rate,count=shape
    fps=float(Fraction(rate))
    start,end=0,count
    if handles is not None:
        if handles<0: raise ValueError('Negative handles')
        start=max(0,min(x['start'] for x in receipt['edits'])-handles)
        end=min(count,max(x['end'] for x in receipt['edits'])+handles)
    if secrets.randbits(1):files.reverse()
    seconds=(end-start)/fps
    rateK=min(1500,int(42000/seconds)-98)
    if rateK<160:raise ValueError('Use a shorter comparison range')
    out.mkdir(exist_ok=False)
    filters=[]
    for i in (0,1):
        filters.append(f'[{i}:v]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS,scale=432:768:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=432:768:(ow-iw)/2:(oh-ih)/2,setsar=1[v{i}]')
        filters.append(f'[{i}:a]atrim=start={start/fps}:end={end/fps},asetpts=PTS-STARTPTS,apad,atrim=duration={seconds}[a{i}]')
    filters.append('[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]')
    movie=out/'comparison.mp4'
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-i',files[0],'-i',files[1],
      '-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-c:v','libx264','-threads','4',
      '-crf','17','-maxrate',str(rateK)+'k','-bufsize',str(2*rateK)+'k','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k',movie],check=True)
    if spec(movie)[-1] != 2*(end-start):raise ValueError('Pair length mismatch')
    key=dict(first=digest(files[0]),second=digest(files[1]),sourceSha256=digest(movie),
             start=start,end=end,fps=fps,secondStartsAt=seconds)
    (out/'private-key.json').write_text(json.dumps(key,indent=2))
    print('Verified pair. Second starts at',seconds,'seconds.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','folder','out'):p.add_argument(name,type=Path)
    p.add_argument('--handles',type=int)
    a=p.parse_args()
    build(a.source,a.folder,a.out,a.handles)
