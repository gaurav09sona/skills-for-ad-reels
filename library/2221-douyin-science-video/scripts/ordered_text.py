"""Consume documented character/stroke order against the real font layer."""
import json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont


def prepare_v3_annotations(plan,width,height,font_path,root,draw,teaching_plan_version=None):
    prepared={}
    for a in plan['annotations']:
        if a['kind']!='text':
            prepared.update(draw.prepare_annotations({**plan,'annotations':[a]},width,height,font_path));continue
        if not a.get('orderedStrokeFile'):
            raise ValueError('v3 knowledge text requires documented orderedStrokeFile; no skeleton fallback')
        if font_path is None:raise ValueError('text annotations require annotationFontFile')
        with TTFont(font_path) as font:
            if font['name'].getDebugName(6)!='DFWaWaSC-W5' or any(ord(c) not in font.getBestCmap() for c in a['text']):raise ValueError('v3 text requires real Wawati SC glyphs')
        f=ImageFont.truetype(str(font_path),a['fontSize']);layer=Image.new('RGBA',(width,height));painter=ImageDraw.Draw(layer)
        sw=a['strokeWidth'];bbox=painter.textbbox((0,0),a['text'],font=f,stroke_width=sw);x,y,w,h=a['rect']
        if bbox[2]-bbox[0]>w or bbox[3]-bbox[1]>h:raise ValueError('annotation text and outline do not fit rect')
        painter.text((x-bbox[0],y-bbox[1]),a['text'],font=f,fill=a['color'],stroke_width=sw,stroke_fill=a['strokeColor'])
        pixels=np.array(layer)
        samples,coverage=compile_text(draw.resolve(root,a['orderedStrokeFile']),a,pixels,root,draw)
        prepared[a['id']]=(pixels,samples,1,coverage)
        if teaching_plan_version == 3:
            data=json.loads(draw.resolve(root,a['orderedStrokeFile']).read_text())
            prepared[a['id']] += ({'strokeCount':len(data['strokes'])},)
    return prepared


def compile_text(path,a,layer,root,draw):
    data=json.loads(Path(path).read_text())
    if data.get('kind')!='ordered-text' or data.get('text')!=a['text'] or data.get('fontIdentity')!='DFWaWaSC-W5':raise ValueError('ordered text differs from source text/font')
    expected=[(i,c) for i,c in enumerate(a['text']) if not c.isspace()]
    chars=data.get('characters',[])
    if [(c.get('characterIndex'),c.get('character')) for c in chars]!=expected:raise ValueError('ordered text character order is incomplete')
    counts={}
    for c in chars:
        src=json.loads(draw.resolve(root,c['source']).read_text());n=len(src['symbols'][c['character']]) if 'symbols' in src else len(src['medians'])
        if not n or c.get('strokeCount')!=n:raise ValueError('ordered text stroke count differs from documented source')
        paths=src['symbols'][c['character']] if 'symbols' in src else src['medians']
        deltas=[(p[-1][0]-p[0][0],(p[-1][1]-p[0][1])*(1 if 'symbols' in src else -1)) for p in paths]
        counts[c['characterIndex']]=(n,c['source'],deltas)
    sequence=[(i,c,k) for i,c in expected for k in range(counts[i][0])]
    strokes=data.get('strokes',[])
    if [(s.get('characterIndex'),s.get('character'),s.get('strokeIndex')) for s in strokes]!=sequence:raise ValueError('ordered text must finish each canonical stroke and character in order')
    samples=[];coverage=[];seen=set();total=0.0;previous=None;height,width=layer.shape[:2]
    for s in strokes:
        if s.get('source')!=counts[s['characterIndex']][1]:raise ValueError('text stroke source differs from character provenance')
        points=s.get('points');draw.points_in_canvas(points,width,height,2)
        if points[0]!=s.get('lockedStart') or points[-1]!=s.get('lockedEnd'):raise ValueError('text stroke direction endpoints differ from locked input')
        dx,dy=counts[s['characterIndex']][2][s['strokeIndex']]
        if (points[-1][0]-points[0][0])*dx+(points[-1][1]-points[0][1])*dy < -1e-6:raise ValueError('text stroke direction reverses documented source')
        if previous is not None:
            length=math.dist(previous,points[0]);steps=max(1,math.ceil(length))
            for k in range(1,steps+1):samples.append((previous[0]+(points[0][0]-previous[0])*k/steps,previous[1]+(points[0][1]-previous[1])*k/steps,False))
            total+=length
        arc=[0.0]
        for u,v in zip(points,points[1:]):arc.append(arc[-1]+math.dist(u,v))
        samples.extend((x,y,True) for x,y in points)
        for item in s.get('coverage',[]):
            if len(item)!=3 or any(type(v) is not int for v in item):raise ValueError('invalid text coverage')
            x,y,k=item
            if not 0<=x<width or not 0<=y<height or not 0<=k<len(points) or not layer[y,x,3] or (x,y) in seen:raise ValueError('invalid or duplicate glyph pixel ownership')
            if math.dist((x,y),points[k])>a['fontSize']*.25:raise ValueError('glyph coverage too far from documented stroke')
            seen.add((x,y));coverage.append((total+arc[k],x,y))
        total+=arc[-1];previous=points[-1]
    if seen!=set(zip(*np.nonzero(layer[:,:,3]>0)[::-1])):raise ValueError('ordered glyph coverage incomplete; no finishing patch')
    return samples,np.array(sorted(coverage),dtype=float)


def validate_guide_prediction(panel, prepared, character_document, fps=30):
    """Check the real authored coverage before encoding, without moving events."""
    from teaching_plan import guide_target_frame
    import render_draw_on as draw
    for event in panel['drawPlan']['events']:
        if event['kind'] != 'annotate': continue
        a=next(a for a in panel['drawPlan']['annotations'] if a['id']==event['targetIds'][0])
        if a['kind'] != 'text': continue
        layer,samples,_,coverage,metadata=prepared[a['id']]
        n=event['endFrame']-event['startFrame']
        if n < metadata['strokeCount']+1:
            raise ValueError(f"{a['id']}: insufficient writing frames for canonical strokes; shorten or reschedule guidance")
        arc=draw.path_arc_lengths(samples)
        if not len(coverage) or arc[-1]<=0 or not samples[-1][2]:
            raise ValueError(f"{a['id']}: guidance needs real final pen-down stroke and complete glyph coverage")
        first_full=next((k for k in range(1,n) if np.searchsorted(coverage[:,0],k/(n-1)*arc[-1]+1e-9,side='right')==len(coverage)),None)
        target=guide_target_frame(a,character_document,fps)
        if first_full is None or not target-1 <= panel['startFrame']+event['startFrame']+first_full <= target:
            raise ValueError(f"{a['id']}: actual glyph completion misses corresponding speech start")
        if not target-1 <= panel['startFrame']+event['endFrame']-1 <= target:
            raise ValueError(f"{a['id']}: final stroke misses corresponding speech start")


def validate_guide_completion(tips, panel, root, captions):
    """Validate first complete pixels AND final pen stroke from rendered frames."""
    from teaching_plan import guide_target_frame
    if not captions:raise ValueError('version 3 guide completion requires captions')
    document=json.loads((root/'captions/字词时间轴.json').read_text())
    if len(tips)!=panel['endFrame']-panel['startFrame']:raise ValueError('guide trajectory duration mismatch')
    for event in panel['drawPlan']['events']:
        if event['kind']!='annotate':continue
        a=next(a for a in panel['drawPlan']['annotations'] if a['id']==event['targetIds'][0])
        # Leaders finish before the associated text, checked by validate_leaders.
        if a.get('bindsTextId'):continue
        frames=tips[event['startFrame']:event['endFrame']]
        if any(type(t.get('annotationVisiblePixels')) is not int or type(t.get('annotationTotalPixels')) is not int
               or t['annotationTotalPixels']<=0 or not 0<=t['annotationVisiblePixels']<=t['annotationTotalPixels']
               or type(t.get('annotationStrokeComplete')) is not bool for t in frames):
            raise ValueError(f"{a['id']}: rendered guide lacks actual glyph/stroke completion measurements")
        if len({t['annotationTotalPixels'] for t in frames})!=1 or any(u['annotationVisiblePixels']>v['annotationVisiblePixels'] for u,v in zip(frames,frames[1:])):
            raise ValueError(f"{a['id']}: guidance pixels must accumulate against a fixed complete layer")
        visible=next((i for i,t in enumerate(frames) if t['annotationVisiblePixels']==t['annotationTotalPixels']),None)
        stroke=next((i for i,t in enumerate(frames) if t['annotationStrokeComplete']),None)
        target=guide_target_frame(a,document,captions.get('fps',30))
        if visible is None or stroke is None or any(not target-1<=panel['startFrame']+event['startFrame']+i<=target for i in [visible,stroke]):
            raise ValueError(f"{a['id']}: rendered glyph/final stroke must complete at corresponding speech start")
        if not frames[stroke]['visible'] or not frames[stroke]['penDown'] or frames[stroke].get('pathProgress')!=1:
            raise ValueError(f"{a['id']}: final stroke measurement differs from the actual pen trajectory")
