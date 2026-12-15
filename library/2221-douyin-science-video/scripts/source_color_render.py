"""v3 source RGB rendering on authored local strokes; old ink/fill is untouched."""
import math
import json
import cv2
import numpy as np
from PIL import Image
from ordered_source import compile_source_plan, check_unit_closures


def render_source(source,panel,masks,root,font,draw,teaching_plan_version=None):
    plan=panel['drawPlan'];height,width=source.shape[:2]
    canvas=draw.pure_background(plan,root,width,height)
    from ordered_text import prepare_v3_annotations
    prepared=prepare_v3_annotations(plan,width,height,font,root,draw,teaching_plan_version)
    if teaching_plan_version == 3:
        from ordered_text import validate_guide_prediction
        document=json.loads((root/'captions/字词时间轴.json').read_text())
        validate_guide_prediction(panel,prepared,document)
    sources=draw.region_sources(source,plan,root,width,height)
    draw.validate_v3_geometry(panel,sources,masks,prepared,root,width,height)
    draw.validate_annotation_clearance(panel,sources,masks,prepared)
    draw.validate_strict_layout(panel,sources,masks,prepared)
    draw.validate_leaders(panel,sources,masks,prepared)
    draw.validate_point_paths(panel,sources,masks,prepared,width)
    compiled={}
    for region,ownership in zip(plan['regions'],masks):
        rgb,ink,tone=sources[region['id']]
        samples,arc,pixels,units=compile_source_plan(draw.resolve(root,region['orderedSourceFile']),region,ink,tone,ownership)
        compiled[region['id']]=(samples,arc,pixels,np.array(Image.open(draw.resolve(root,region['sourceFile'])).convert('RGBA')),units)
    def geometry(event):
        if event['kind']=='reveal':return compiled[event['targetIds'][0]][0]
        if event['kind']=='annotate':return prepared[event['targetIds'][0]][1]
        return draw.path_events([event['points']],spacing=1)
    overlays={};active=None;previous=None;consumed=0;pixel_cursor=0
    bridges=draw.short_transition_pairs(plan)
    for frame in range(panel['endFrame']-panel['startFrame']):
        event=next((e for e in plan['events'] if e['startFrame']<=frame<e['endFrame']),None)
        tip=dict(x=0,y=0,visible=False,penDown=False,phase='hold',regionId=None,eventId=None,newInkPixels=0)
        if event:
            kind=event['kind'];target=event['targetIds'][0] if event['targetIds'] else None
            tip.update(phase=kind,regionId=target,eventId=event['id'])
            if kind!='hold':
                if active!=event['id']:
                    active=event['id'];samples=list(geometry(event));consumed=0;pixel_cursor=0;last_down=None
                    entry=0.0
                    if teaching_plan_version != 3 and previous and previous['visible']:
                        entry=math.dist((previous['x'],previous['y']),samples[0][:2])
                        samples=[(previous['x'],previous['y'],False),(samples[0][0],samples[0][1],False)]+samples
                    arc=compiled[target][1] if teaching_plan_version == 3 and kind=='reveal' else draw.path_arc_lengths(samples)
                    if kind=='reveal':
                        pixels=compiled[target][2];pixel_arc=pixels[:,0]+entry;rgb=compiled[target][3]
                        unit_cursor=0;unit_shown=np.zeros((height,width),bool)
                    elif kind=='annotate':
                        layer,_,radius=prepared[target][:3];reveal=np.zeros((height,width),np.uint8)
                        glyph_pixels=prepared[target][3] if len(prepared[target])>3 else None
                        glyph_cursor=0
                rank=frame-event['startFrame'];n=event['endFrame']-event['startFrame'];progress=rank/max(1,n-1)
                distance=progress*float(arc[-1]);x,y,down,stop=draw.sample_path_at_distance(samples,arc,distance)
                if rank==0:stop=0;down=False
                tip.update(x=x,y=y,visible=True,penDown=down if kind!='point' else False,pathProgress=progress)
                if kind=='reveal':
                    end=0 if rank==0 else int(np.searchsorted(pixel_arc,distance+1e-9,side='right'))
                    fresh=pixels[pixel_cursor:end];xx=fresh[:,1].astype(int);yy=fresh[:,2].astype(int)
                    alpha=rgb[yy,xx,3:4].astype(float)/255
                    canvas[yy,xx]=np.rint(canvas[yy,xx]*(1-alpha)+rgb[yy,xx,:3]*alpha).astype(np.uint8)
                    tip['newInkPixels']=len(fresh);pixel_cursor=end
                    unit_shown[yy,xx]=True
                    unit_cursor=check_unit_closures(compiled[target][4],unit_cursor,unit_shown,distance-entry)
                    if rank==n-1 and end!=len(pixels):raise ValueError('incomplete source reveal; refusing finish-frame patch')
                elif kind=='annotate':
                    before_count=np.count_nonzero((reveal>0)&(layer[:,:,3]>0))
                    if glyph_pixels is not None:
                        last=0 if rank==0 else int(np.searchsorted(glyph_pixels[:,0]+entry,distance+1e-9,side='right'))
                        fresh=glyph_pixels[glyph_cursor:last];xx=fresh[:,1].astype(int);yy=fresh[:,2].astype(int)
                        reveal[yy,xx]=255;glyph_cursor=last
                    for sx,sy,pen in ([] if glyph_pixels is not None else samples[consumed:stop]):
                        if pen:
                            a=last_down or (sx,sy);cv2.line(reveal,tuple(round(v) for v in a),(round(sx),round(sy)),255,radius*2+1,cv2.LINE_AA);last_down=(sx,sy)
                        else:last_down=None
                    if glyph_pixels is None and rank>0 and down:
                        a=last_down or (x,y);cv2.line(reveal,tuple(round(v) for v in a),(round(x),round(y)),255,radius*2+1,cv2.LINE_AA);last_down=(x,y)
                    shown=layer.copy();shown[:,:,3]=np.minimum(layer[:,:,3],reveal);overlays[target]=shown
                    tip['newInkPixels']=int(np.count_nonzero((reveal>0)&(layer[:,:,3]>0))-before_count)
                    if teaching_plan_version == 3:
                        tip.update(annotationVisiblePixels=int(np.count_nonzero(shown[:,:,3])),annotationTotalPixels=int(np.count_nonzero(layer[:,:,3])),annotationStrokeComplete=bool(progress==1 and stop==len(samples) and down))
                    if rank==n-1 and np.any((layer[:,:,3]>0)&(reveal==0)):raise ValueError('annotation path did not cover its layer')
                consumed=stop
            elif frame in bridges:
                prev,nxt=bridges[frame];a=geometry(prev)[-1][:2];b=geometry(nxt)[0][:2]
                q=(frame-prev['endFrame']+1)/(nxt['startFrame']-prev['endFrame']+1)
                tip.update(x=a[0]*(1-q)+b[0]*q,y=a[1]*(1-q)+b[1]*q,visible=True,phase='pen-up-transition')
        composed=Image.fromarray(canvas).convert('RGBA')
        for overlay_layer in overlays.values():composed=Image.alpha_composite(composed,Image.fromarray(overlay_layer))
        previous=dict(tip)
        yield np.array(composed.convert('RGB')),tip
