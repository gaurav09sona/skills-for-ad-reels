"""Evidence bookkeeping gate. Does not evaluate aesthetic quality or inspect pixels."""
import argparse, json, sys
from pathlib import Path
VIEWS = ('hero_front','hero_three_quarter','face_native_closeup','scene_wide','scene_medium')
CHECKS = ('rounded_silhouette','smooth_normals_and_edges','hair_and_face_appeal','rich_color_and_value_separation','directional_light_and_contacts','material_response','world_detail_and_layering','readable_framing')
def validate(data, base):
    errors=[]
    def nonempty(v): return isinstance(v,str) and bool(v.strip())
    def image_path(v):
        if not nonempty(v): return None
        p=(base/v).resolve()
        return p if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp') and p.stat().st_size>0 else None
    if not isinstance(data,dict): return ['Review must be a JSON object']
    if data.get('version')!=2: errors.append('Review version must be 2')
    for k in ('reviewer','renderer_settings'):
        if not nonempty(data.get(k)): errors.append(f'Missing {k}')
    views=data.get('views',{}); views=views if isinstance(views,dict) else {}
    paths=[]
    for k in VIEWS:
        path=image_path(views.get(k))
        if path is None: errors.append(f'Missing evidence image: {k}')
        else: paths.append(path)
    if len(set(paths))!=len(paths): errors.append('Each required view must have a distinct image path')
    checks=data.get('checks',{}); checks=checks if isinstance(checks,dict) else {}
    for k in CHECKS:
        item=checks.get(k,{})
        if not isinstance(item,dict): item={}
        if item.get('status')!='pass': errors.append(f'BLOCK: {k} is not pass')
        if not nonempty(item.get('finding')): errors.append(f'Missing visual finding: {k}')
        evidence=item.get('evidence',[])
        if not isinstance(evidence,list) or not evidence or any(image_path(v) is None for v in evidence): errors.append(f'Missing/invalid evidence: {k}')
    return errors
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('review',type=Path); a=p.parse_args()
    try: errors=validate(json.loads(a.review.read_text(encoding='utf-8')),a.review.resolve().parent)
    except (OSError,ValueError) as e: errors=[str(e)]
    if errors:
        print('LOOKDEV BLOCKED\n'+'\n'.join('- '+x for x in errors)); sys.exit(1)
    print('Evidence bookkeeping passed. Aesthetic approval remains a human/vision judgment.')
