"""Validate portable animation planning manifests. No external packages."""
import argparse, json, math, re, sys
from pathlib import Path

ID = re.compile(r'^[a-z][a-z0-9_-]*$')
def validate(data, root=Path('.'), check_files=False):
    errors, warnings = [], []
    def err(msg): errors.append(msg)
    def obj(x, label):
        if not isinstance(x, dict): err(f'{label}: expected object'); return {}
        return x
    def seq(x, label):
        if not isinstance(x, list): err(f'{label}: expected list'); return []
        return x
    def string(x, label):
        if not isinstance(x, str) or not x.strip(): err(f'{label}: expected nonempty string'); return ''
        return x
    def integer(x, label, lo=0):
        if type(x) is not int or x < lo: err(f'{label}: expected integer >= {lo}'); return lo
        return x
    def ident(x, label, seen):
        x = string(x, label)
        if not ID.fullmatch(x): err(f'{label}: invalid identifier')
        if x in seen: err(f'{label}: duplicate {x}')
        seen.add(x); return x
    def path(x, label, builtin=False):
        x = string(x, label)
        if builtin and x.startswith('builtin:'):
            if not ID.fullmatch(x[8:]): err(f'{label}: invalid builtin ID')
            return
        p = Path(x)
        if not x or p.is_absolute() or ':' in x or '\\' in x or '..' in p.parts or x in ('.',''):
            err(f'{label}: use safe project-relative POSIX path'); return
        try:
            dest=(root/p).resolve(); dest.relative_to(root.resolve())
            if check_files and not dest.is_file(): err(f'{label}: file missing: {x}')
        except (ValueError,OSError): err(f'{label}: path escapes project')
    d=obj(data,'project');
    if type(d.get('version')) is not int or d.get('version') != 1: err('version: expected 1')
    string(d.get('title'),'title'); integer(d.get('seed'),'seed')
    fmt=obj(d.get('format'),'format'); w=integer(fmt.get('width'),'width',2); h=integer(fmt.get('height'),'height',2); fps=integer(fmt.get('fps'),'fps',1); n=integer(fmt.get('total_frames'),'total_frames',1)
    if w%2 or h%2: err('format: dimensions must be even')
    if fps>120: err('fps: maximum 120')
    policy=d.get('audio_policy')
    if policy not in ('silent','sfx'): err('audio_policy: expected silent or sfx')
    aids,cids,sids=set(),set(),set()
    for i,a in enumerate(seq(d.get('assets'),'assets')):
        a=obj(a,f'assets[{i}]'); label=f'assets[{i}]'; ident(a.get('id'),label+'.id',aids); string(a.get('type'),label+'.type'); string(a.get('license'),label+'.license'); path(a.get('source'),label+'.source',True)
    for i,c in enumerate(seq(d.get('characters'),'characters')):
        c=obj(c,f'characters[{i}]'); label=f'characters[{i}]'; ident(c.get('id'),label+'.id',cids); asset=string(c.get('asset'),label+'.asset')
        if asset not in aids: err(label+': unknown asset')
        string(c.get('identity'),label+'.identity')
    if aids & cids: err('asset and character IDs must be globally distinct')
    end=0
    for i,s in enumerate(seq(d.get('shots'),'shots')):
        s=obj(s,f'shots[{i}]'); label=f'shots[{i}]'; ident(s.get('id'),label+'.id',sids); start=integer(s.get('start'),label+'.start'); stop=integer(s.get('end'),label+'.end',1)
        if start!=end: err(label+': gap, overlap or out-of-order shot')
        if not start<stop<=n: err(label+': invalid shot range')
        end=stop; string(s.get('beat'),label+'.beat'); string(s.get('lighting'),label+'.lighting'); camera=obj(s.get('camera'),label+'.camera')
        for k in ('framing','motion'): string(camera.get(k),label+'.camera.'+k)
        target=string(camera.get('target'),label+'.camera.target')
        if target not in aids|cids: err(label+': unknown camera target')
        active=set()
        for j,a in enumerate(seq(s.get('actors'),label+'.actors')):
            a=obj(a,label+'.actor'); c=string(a.get('character'),label+'.actor.character')
            if c not in cids: err(label+': unknown actor '+c)
            if c in active: err(label+': repeated actor '+c)
            active.add(c)
            for k in ('action','expression'): string(a.get(k),label+'.actor.'+k)
            if 'contact_frame' in a:
                f=integer(a['contact_frame'],label+'.contact_frame')
                if not start<=f<stop: err(label+': contact outside shot')
        for fx in seq(s.get('effects'),label+'.effects'):
            fx=obj(fx,label+'.effect'); string(fx.get('id'),label+'.effect.id'); f=integer(fx.get('frame'),label+'.effect.frame')
            if not start<=f<stop: err(label+': effect outside shot')
    if end!=n: err('shots: must cover all frames')
    cues=seq(d.get('audio'),'audio')
    if policy=='silent' and cues: err('silent policy conflicts with audio cues')
    if policy=='sfx' and not cues: warnings.append('SFX planned but no cues; not final-audio ready')
    for i,a in enumerate(cues):
        a=obj(a,f'audio[{i}]'); label=f'audio[{i}]'; f=integer(a.get('frame'),label+'.frame'); path(a.get('file'),label+'.file'); g=a.get('gain_db')
        if f>=n: err(label+': cue outside timeline')
        if type(g) not in (int,float) or not -60<=g<=12: err(label+': gain_db must be -60..12')
    return errors,warnings

def main():
    p=argparse.ArgumentParser(); p.add_argument('manifest',type=Path); p.add_argument('--check-files',action='store_true'); a=p.parse_args()
    try: d=json.loads(a.manifest.read_text(encoding='utf-8')); e,w=validate(d,a.manifest.parent,a.check_files)
    except (OSError,ValueError) as exc: e,w=[str(exc)],[]
    print(json.dumps({'ok':not e,'errors':e,'warnings':w},indent=2)); return 1 if e else 0
if __name__=='__main__': sys.exit(main())
