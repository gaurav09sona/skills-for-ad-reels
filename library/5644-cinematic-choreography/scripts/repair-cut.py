"""Apply clean replacement footage to a CFR cut, preserving the original soundtrack."""
import argparse, hashlib, json, subprocess, tempfile
from fractions import Fraction
from pathlib import Path

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def pcm(path):
    p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',path,'-map','0:a:0','-f','s32le','-'],stdout=subprocess.PIPE)
    value=hashlib.file_digest(p.stdout,'sha256').hexdigest()
    if p.wait(): raise ValueError('Incomplete soundtrack decode')
    return value

def spec(path):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
        '-show_entries','stream=width,height,avg_frame_rate,r_frame_rate,nb_read_frames','-of','json',path]))['streams'][0]
    if Fraction(data['avg_frame_rate'])!=Fraction(data['r_frame_rate']): raise ValueError('Use constant frame rate footage')
    return [data['width'],data['height'],data['r_frame_rate'],int(data['nb_read_frames'])]

def checked(root,name):
    p=(root/name).resolve()
    if not p.is_relative_to(root) or not p.is_file():raise ValueError('Expected project-local file')
    return p

def render(root,plan,out):
    root=root.resolve()
    base=checked(root,'film.mp4')
    shape=spec(base)
    source=digest(base)
    if source!=plan['sourceSha256']:raise ValueError('Wrong baseline')
    shots=json.loads(checked(root,'shots.json').read_text())
    changes=plan['changes']
    lookup={x['id']:x for x in changes}
    if not lookup or len(lookup)!=len(changes):raise ValueError('Missing or duplicate repair')
    if out.exists():raise ValueError('Choose a new candidate directory')
    inputs=[]
    edits=[]
    cursor=0
    for row in shots:
        if row['start']!=cursor or row['end']<=cursor:raise ValueError('Invalid shot coverage')
        cursor=row['end']
        before=checked(root,row['file'])
        change=lookup.pop(row['id'],None)
        take=before if not change else checked(root,change['file'])
        if spec(take)!=shape[:3]+[row['end']-row['start']]:raise ValueError('Mismatched shot '+row['id'])
        if change:
            if digest(take)==digest(before):raise ValueError('Unchanged shot')
            if not all(str(change.get(k) or '').strip() for k in ('problem','repair','test','preserve')):raise ValueError('Missing viewer test')
            edits.append({**change,'start':row['start'],'end':row['end'],'sha256':digest(take),'previous':digest(before)})
        inputs+=['-i',take]
    if lookup or cursor!=shape[-1]:raise ValueError('Missing target or incomplete coverage')
    audio=pcm(base)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        folder=Path(tmp)
        (folder/'captions.ass').write_bytes(checked(root,'captions.ass').read_bytes())
        graph=''.join(f'[{i}:v:0]' for i in range(len(shots)))+f'concat=n={len(shots)}:v=1:a=0,ass=captions.ass[v]'
        movie=folder/'candidate.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror',*inputs,'-i',base,'-filter_complex',graph,
            '-map','[v]','-map',f'{len(shots)}:a:0','-r',shape[2],'-c:v','libx264','-threads','4','-crf','16',
            '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',movie],cwd=folder,check=True)
        if pcm(movie)!=audio or spec(movie)!=shape:raise ValueError('Soundtrack or picture length changed')
        receipt=dict(sourceSha256=source,candidateSha256=digest(movie),audioSha256=audio,shape=shape,edits=edits,
                     captionsSha256=digest(folder/'captions.ass'),approved=False)
        (folder/'receipt.json').write_text(json.dumps(receipt,indent=2))
        folder.rename(out)
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['project','plan','output']:p.add_argument(key,type=Path)
    a=p.parse_args()
    print(json.dumps(render(a.project,json.loads(a.plan.read_text()),a.output.resolve())))
