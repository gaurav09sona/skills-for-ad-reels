"""Build an offline, versioned review board or check evidence before submission."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import quote

def read(p):
    return json.loads(p.read_text())

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def packet(folder, verify=False):
    data=read(folder/'inspection.json')
    target={k:data[k] for k in ('cut','revision','variant','sha256')}
    movie,=folder.glob('movie.*')
    if digest(movie)!=data['sha256']:raise ValueError('Export has changed')
    for key,h in data['images'].items():
        if not key.isdecimal() or digest(folder/f'f{key}.jpg')!=h:raise ValueError('Image changed')
    if verify:
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            cmd=[sys.executable,str(Path(__file__).with_name('direction.py')),str(movie),str(d/'decode'),
                 '--cut',data['cut'],'--revision',str(data['revision']),'--variant',data['variant']]
            if data['boundarySource']=='timeline':
                (d/'cuts').write_text(json.dumps([b['start'] for b in data['beats'] if b['boundary']]))
                cmd+=['--boundaries',str(d/'cuts')]
            subprocess.run(cmd,check=True,stdout=sys.stderr)
            again=read(d/'decode/inspection.json')
            for key in ('sha256','fps','frames','images','beats'):
                if data[key]!=again[key]:raise ValueError('Decode mismatch: '+key)
    return data,target,movie

def build(folders,output,ledger):
    films=[]
    for folder in folders:
        data,target,movie=packet(folder)
        base=quote(os.path.relpath(folder.resolve(),output.resolve().parent))+'/'
        films.append(dict(target=target,base=base,movie=base+quote(movie.name),beats=data['beats'],fps=data['fps'],
                          boundarySource=data['boundarySource']))
    bundle={'films':films,'ledger':read(ledger) if ledger else []}
    encoded=json.dumps(bundle,ensure_ascii=True).replace('<',r'\u003c')
    page=Path(__file__).with_name('direction-board.html').read_text()
    output.write_text(page.replace('/*DATA*/',encoded))

def submit(folder,notes):
    data,target,_=packet(folder,True)
    report=read(notes)
    if target!=report['target']:raise ValueError('Stale or unrelated review')
    rows=report['findings']
    by_id={r['id']:r for r in rows}
    if len(rows)!=len(by_id):raise ValueError('Duplicate review')
    ranges=[]
    for beat in data['beats']:
        r=by_id.pop(beat['id'],None)
        n=r['frame'] if r else beat['start']
        if n not in beat['samples'] or not beat['start']<=n<beat['end']:raise ValueError('Not a sampled frame in this range')
        proof={'imageSha256':data['images'][str(n)]}
        if beat['audio']:proof['audioSha256']=beat['audio']['audioSha256']
        if r:r.update(proof)
        ranges.append(dict(id=beat['id'],start=beat['start'],end=beat['end'],sample=n,**proof))
    if by_id:raise ValueError('Unknown range')
    return dict(action='critique',target=target,evidenceTarget=target,frames=data['frames'],ranges=ranges,
                findings=rows,listening=report['listening'])

def record(path,proposal,expected):
    # Serialize concurrent edits. Old entries remain inspectable after supersession.
    import fcntl
    with path.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        history=read(path) if path.exists() else []
        if len(history)!=expected:raise ValueError('Read current decision revision before retrying')
        row=read(proposal)
        fields={'id','rule','source','status','variants','shots','verify'}
        if set(row)!=fields or row['status'] not in ['approved','proposed','retired']:raise ValueError('Invalid decision')
        if not all(isinstance(row[k],str) and row[k].strip() for k in fields-{'variants','shots'}):raise ValueError('Missing decision source or verification')
        for k in ['variants','shots']:
            if not isinstance(row[k],list) or not all(isinstance(v,str) and v for v in row[k]):raise ValueError(k)
        if not row['variants']:raise ValueError('Explicit scope required')
        history.append(row)
        with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:
            json.dump(history,f,indent=2)
        os.replace(f.name,path)
        return dict(revision=len(history),decisions=list({r['id']:r for r in history}.values()))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='cmd',required=True)
    b=sub.add_parser('build')
    b.add_argument('output',type=Path)
    b.add_argument('folders',type=Path,nargs='+')
    b.add_argument('--ledger',type=Path)
    s=sub.add_parser('verify')
    s.add_argument('folder',type=Path)
    s.add_argument('notes',type=Path)
    d=sub.add_parser('record')
    d.add_argument('ledger',type=Path)
    d.add_argument('decision',type=Path)
    d.add_argument('expected',type=int)
    a=p.parse_args()
    if a.cmd=='build':build(a.folders,a.output,a.ledger)
    elif a.cmd=='verify':print(json.dumps(submit(a.folder,a.notes)))
    else:print(json.dumps(record(a.ledger,a.decision,a.expected)))
