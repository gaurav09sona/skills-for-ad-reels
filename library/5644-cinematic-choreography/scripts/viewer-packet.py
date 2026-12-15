"""Prepare an audience draft after the independent review. Never fabricate reactions."""
import argparse, hashlib, json
from pathlib import Path

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def packet(folder, leads, response):
    data=json.loads((folder/'inspection.json').read_text())
    original,=folder.glob('movie.*')
    sha=digest(original)
    if sha!=data['sha256'] or sha!=leads['sha256'] or data['frames']!=leads['frames'] or data['fps']!=leads['fps']: raise ValueError('Source changed')
    frames=data['frames']
    target={k:data[k] for k in ('cut','variant','revision','sha256')}
    joins=[{k:j[k] for k in ('frame','immediate','settled')} for j in leads['joins']]
    cuts=[b['start'] for b in data['beats'] if b['boundary']]
    if cuts!=[j['frame'] for j in joins]: raise ValueError('Missing handoffs')
    draft=dict(action='audience',target=target,evidenceTarget=target,sourceFrames=leads['frames'],frames=frames,boundaries=cuts,joins=joins)
    draft['cueChecks']=[dict(start=p['start'],end=p['end'],kind='expression' if ' ' in p['cue'] else 'subject',cue=p['cue']) for p in leads['prompts'] if 'cue' in p]
    draft['cueChecks'] += [dict(start=p['start'],end=p['end'],kind='motion',cue=p['check']) for p in leads['motion']]
    if not response: return draft
    if response.get('status')!='completed' or response.get('sourceSha256')!=sha:
        raise ValueError('Unverified provider response')
    report=response['report']
    if report['audioCoverage']!='heard' or response['sourceMedia']['hasAudioStream'] is not True:
        raise ValueError('No heard soundtrack')
    if not response.get('providerRequestId') or not response.get('model'):raise ValueError('Missing provider receipt')
    scenes=[]
    for scene in report['scenes']:
        a,b=[round(scene[key]*data['fps']) for key in ('startSeconds','endSeconds')]
        if b>frames and b-frames<=1: b=frames
        scenes.append(dict(start=a,end=b,heard=scene['audioEvidence'],seen=scene['visualEvidence'],alignment='unknown'))
    draft['viewing']=dict(sourceSha256=sha,mode='provider',model=response['model'],
                          requestId=response['providerRequestId'],audioCoverage='heard',scenes=scenes)
    return draft

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('folder','leads'):p.add_argument(arg,type=Path)
    p.add_argument('--response',type=Path)
    args=p.parse_args()
    print(json.dumps(packet(args.folder,json.loads(args.leads.read_text()),
          json.loads(args.response.read_text()) if args.response else None),indent=2))
