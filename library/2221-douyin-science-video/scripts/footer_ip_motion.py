"""Deterministic footer state from the sole manifest configuration.

Used to place the exact G5 completion-frame sprite; G6 consumes the same
positions, pose phases and source alpha rather than resetting on captions.
"""
import math
from PIL import Image

def state_at(ip,frame,fps=30):
    if ip.get('version',1)>=2:
        from footer_ip_v2 import state_at as v2_state
        return v2_state(ip,frame,fps)
    t=ip['timing'];move=ip['movement'];layout=ip['layout'];geo=ip['assetGeometry']
    first=t['firstSpeechFrame']+t['fadeInFrames']
    if frame<first or frame>=t['ctaStartFrame']:return {'visible':False}
    elapsed=float(frame-first);silent=False;silent_elapsed=0
    for a,b in t['silentTransitionRanges']:
        elapsed-=max(0,min(frame,b)-max(first,a))
        silent|=a<=frame<b
        if a<=frame<b:silent_elapsed=frame-a
    speed=move['speedPxPerSec']/fps;left,right=geo['rootXRange'];x=float(move['startX']);direction=move['initialDirection']
    remaining=elapsed;phase='walk';phase_time=0.
    for _ in range(1000):
        endpoint=right if direction=='right' else left
        travel=abs(endpoint-x)/speed
        if remaining<travel:
            x+=remaining*speed*(1 if direction=='right' else -1);phase='walk';phase_time=remaining;break
        remaining-=travel;x=endpoint
        if remaining<move['edgePauseFrames']:phase='stop';phase_time=remaining;break
        remaining-=move['edgePauseFrames']
        if remaining<move['turnFrames']:phase='turn';phase_time=remaining;break
        remaining-=move['turnFrames'];direction='left' if direction=='right' else 'right'
    else:raise ValueError('footer route overflow')
    kind=('turn-left' if direction=='right' else 'turn-right') if phase=='turn' else phase+'-'+direction
    if silent:kind='stop-'+direction;phase_time=min(silent_elapsed,35)
    for reaction in ip['reactions']:
        if reaction['startFrame']<=frame<reaction['endFrame']:
            kind=reaction['motionId'];phase_time=frame-reaction['startFrame']
    motion=next(m for m in ip['motions'] if m['id']==kind);duration=sum(f['durationFrames'] for f in motion['frames'])
    if phase=='walk' and not silent and not kind.startswith('blink-'):
        world_cycle=motion['cycleTravelPx']*geo['displayScale']
        phase_time=(phase_time*speed/world_cycle*duration)%duration
    else:phase_time=min(phase_time,duration-1e-6)
    selected=motion['frames'][-1]
    for f in motion['frames']:
        if phase_time<f['durationFrames']:selected=f;break
        phase_time-=f['durationFrames']
    scale=geo['displayScale'];ax,ay=selected['footAnchorPx']
    return {'visible':True,'x':x,'footY':layout['footY'],'scale':scale,'file':selected['file'],'footAnchorPx':[ax,ay],'left':x-ax*scale,'top':layout['footY']-ay*scale,'opacity':min(1,(frame-first+1)/t['fadeInFrames']),'motionId':kind,'phase':phase,'direction':direction,'silent':silent}

def composite_at(image,ip,frame,root):
    state=state_at(ip,frame)
    if not state['visible']:return image
    sprite=Image.open(root/state['file']).convert('RGBA')
    sprite=sprite.resize((round(sprite.width*state['scale']),round(sprite.height*state['scale'])),Image.Resampling.LANCZOS)
    if state['opacity']<1:sprite.putalpha(sprite.getchannel('A').point(lambda a:round(a*state['opacity'])))
    image.alpha_composite(sprite,(round(state['left']),round(state['top'])))
    return image
