"""Deterministic walk / stand / sit and semantic actions, independent of captions."""
import math
_CACHE={}

def iter_sprites(motion):
    """All PNGs to copy, measure or stage for a motion, including alternative stops."""
    seen = set()
    for row in [motion['frames'], motion.get('startFrames', []),
                *motion.get('phaseLandings', []), *motion.get('startLandings', [])]:
        for sprite in row:
            if sprite['file'] not in seen:
                seen.add(sprite['file'])
                yield sprite


def select(m,phase,loop=False):
    duration=sum(f['durationFrames'] for f in m['frames'])
    phase=phase%duration if loop else min(max(0,phase),duration-1e-6)
    for f in m['frames']:
        if phase<f['durationFrames']:return f
        phase-=f['durationFrames']
    return m['frames'][-1]

def trajectory(m,phase):
    keys=m.get('trajectory',{}).get('keyframes',[[0,0,0]])
    if phase<=keys[0][0]:return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if phase<=b[0]:
            p=(phase-a[0])/(b[0]-a[0]);p=p*p*(3-2*p)
            return [a[i]+(b[i]-a[i])*p for i in (1,2)]
    return keys[-1][1:]


def set_sprite(state, sprite):
    ax, ay = sprite['footAnchorPx']
    state.update(file=sprite['file'], footAnchorPx=[ax, ay],
                 left=state['x'] - ax * state['scale'],
                 top=state['footY'] - ay * state['scale'])


def eased_distance(position, length, ramp):
    """Integrate a short acceleration and deceleration, reaching the exact end."""
    if length <= 0:
        return 0.
    ramp = min(ramp, length / 4)
    if position < ramp:
        area = position**2 / (2*ramp)
    elif position > length-ramp:
        area = length-ramp - (length-position)**2 / (2*ramp)
    else:
        area = position-ramp/2
    return area * length / (length-ramp)


def planted_run(states, i, j, k, walk, stop, origin_x, speed):
    cycle = len(stop['phaseLandings'])
    sign = 1 if states[i]['direction'] == 'right' else -1
    length = abs(states[j-1]['x'] - origin_x)
    stride = walk['cycleTravelPx'] * states[i]['scale']
    start = states[i]['x']
    span = abs(states[j-1]['x'] - start)
    launch = walk.get('startFrames', [])
    for state in states[i:j]:
        distance = eased_distance(abs(state['x'] - start), span, 5*speed)
        # Include the first frame at rest, without borrowing a frame from a cue.
        distance = distance * length / span if span else length
        state['x'] = origin_x + sign*distance
        absolute_phase = round(distance * cycle / stride)
        phase = absolute_phase % cycle
        sprite = launch[absolute_phase] if absolute_phase < len(launch) else select(walk, phase, True)
        set_sprite(state, sprite)
    if k == j:
        return
    last = sprite
    gather = (stop['startLandings'][absolute_phase] if absolute_phase < len(launch)
              else stop['phaseLandings'][phase])
    for n, state in enumerate(states[j:k]):
        t = round(12*n/min(12, max(1, k-j-1)))
        if not n or (t < 2 and gather):
            sprite = last
        elif 2 <= t < 12 and gather:
            sprite = gather[t//2-1]
        else:
            sprite = select(stop, min(18, max(12, t)))
        set_sprite(state, sprite)


def contact_runs(states, motions, start_position, speed):
    """Finish each walking run on a compatible foot without moving story anchors."""
    i = 0
    while i < len(states):
        first = states[i]
        if first.get('phase') != 'walk':
            i += 1
            continue
        walk = motions[first['motionId']]
        stop = motions['stop-' + first['direction']]
        cycle = sum(f['durationFrames'] for f in walk['frames'])
        stride = walk['cycleTravelPx'] * first['scale']
        start_x = first['x']
        j = i
        while j < len(states):
            if states[j].get('motionId') == walk['id']:
                j += 1
                continue
            # A brief explicit silence holds the current drawing and resumes the step.
            k = j
            while k < len(states) and states[k].get('phase') == 'rest':
                k += 1
            if j < k < len(states) and k - j < 12 and states[k].get('motionId') == walk['id']:
                j = k
                continue
            break
        k = j
        while k < len(states) and states[k].get('motionId') == stop['id']:
            k += 1
        if 'phaseLandings' in stop:
            origin_x = states[i-1].get('x', start_position) if i else start_position
            planted_run(states, i, j, k, walk, stop, origin_x, speed)
            i = k
            continue
        raw = abs(states[j - 1]['x'] - start_x) * cycle / stride
        contacts = walk['contactPhases']
        candidates = [(turn * cycle + p, slot) for turn in (int(raw // cycle), int(raw // cycle) + 1)
                      for slot, p in enumerate(contacts)]
        contact, slot = min(candidates, key=lambda item: abs(item[0] - raw))
        # Distribute small phase corrections over the run. A short walk keeps its
        # own cadence and uses the first stopping exposures to finish the step.
        factor = contact / raw if k > j and raw and abs(contact - raw) <= .12 * raw else 1
        for n in range(i, j):
            local = abs(states[n]['x'] - start_x) * cycle / stride * factor
            sprite = select(walk, round(local), True)
            set_sprite(states[n], sprite)
        if k > j:
            phase = round(raw * factor)
            span = k - j
            approach = min(abs(contact - phase) + 1, max(1, min(6, span // 2)))
            entry = stop['contactStarts'][slot]
            neutral = max(stop['contactStarts'])
            closing = max(1, min(neutral - entry, span - approach - 1))
            for n in range(span):
                if n < approach:
                    t = n / max(1, approach - 1)
                    sprite = select(walk, round(phase + t * (contact - phase)), True)
                else:
                    t = n - approach
                    local = entry + t * (neutral - entry) / closing if t <= closing else neutral + t - closing
                    sprite = select(stop, local)
                if n == span - 1 and span > 1:
                    sprite = stop['frames'][-1]
                set_sprite(states[j + n], sprite)
        i = k


def seated_intervals(ip, motions):
    """Reserve sit/stand time around seated reactions; their spoken cue stays fixed."""
    blocks = [dict(b) for b in ip.get('restBlocks', [])]
    standing, seated = [], []
    for event in sorted(ip['interactions'], key=lambda e: e['startFrame']):
        m = motions[event['motionId']]
        if m['entryPose'] != 'seated' or m['exitPose'] != 'seated':
            standing.append(event)
            continue
        start = event['startFrame'] - 24 - 36
        end = event['startFrame'] + event['durationFrames'] + 36 + 12
        if seated and seated[-1]['startFrame'] + seated[-1]['durationFrames'] > event['startFrame']:
            raise ValueError('Overlapping seated reactions: ' + event['id'])
        seated.append(event)
        shared = [b for b in blocks if b.get('posture') == 'seated'
                  and start <= b['endFrame'] and b['startFrame'] <= end]
        if shared:
            start = min([start] + [b['startFrame'] for b in shared])
            end = max([end] + [b['endFrame'] for b in shared])
            blocks = [b for b in blocks if b not in shared]
        blocks.append(dict(id=shared[0]['id'] if shared else event['id'],
                           posture='seated', startFrame=start, endFrame=end))
    return standing, seated, blocks


def compile_states(ip):
    motions={m['id']:m for m in ip['motions']};t=ip['timing'];move=ip['movement'];geo=ip['assetGeometry'];layout=ip['layout']
    first=t['firstSpeechFrame']+t['fadeInFrames'];end=t['ctaStartFrame'];scale=geo['displayScale'];x=move['startX'];direction=move['initialDirection'];speed=move['speedPxPerSec']/30
    left,right=geo['rootXRange'];phase='walk';phaseTime=0;walkTime=0
    adaptive = all(motions.get('walk-' + side, {}).get('contactPhases')
                   and motions.get('stop-' + side, {}).get('contactStarts') for side in ('left', 'right'))
    interactions, seated, blocks = (seated_intervals(ip, motions) if adaptive else
                                    (ip['interactions'], [], ip.get('restBlocks', [])))
    events=[]
    for event in interactions:
        events.append(dict(event,entryStartFrame=max(first,event['startFrame']-24),actionEndFrame=event['startFrame']+event['durationFrames'],endFrame=event['startFrame']+event['durationFrames']+12))
    for b in blocks:
        events.append({'id':b['id'],'motionId':'idle' if b.get('posture')=='standing' else 'sit-idle','posture':b.get('posture','seated'),'startFrame':b['startFrame']+24,'entryStartFrame':b['startFrame'],'actionEndFrame':b['endFrame']-12,'endFrame':b['endFrame'],'rest':True})
    events.sort(key=lambda e:e['entryStartFrame'])
    for a,b in zip(events,events[1:]):
        if a['endFrame']>b['entryStartFrame'] and a['actionEndFrame']<=b['entryStartFrame']:
            a['endFrame']=b['entryStartFrame'];a['exitMode']='hold-neutral';b['neutralEntry']=True
    assert all(a['endFrame']<=b['entryStartFrame'] for a,b in zip(events,events[1:])), 'IP action overlap'
    active=None;frames=[];previousFile=None
    for frame in range(end):
        if frame<first:frames.append({'visible':False});continue
        silent=any(a<=frame<b for a,b in t['silentTransitionRanges'])
        event=next((e for e in events if e['entryStartFrame']<=frame<e['endFrame']),None)
        kind=None;local=0;eventId=None
        if event:
            if active!=event['id']:
                active=event['id'];phase='walk';phaseTime=0;walkTime=0
            eventId=event['id'];d=frame-event['entryStartFrame'];entryLen=event['startFrame']-event['entryStartFrame']
            if frame<event['startFrame']:
                if event.get('neutralEntry'):kind='idle';local=0
                elif d<max(0,entryLen-12):kind='stop-'+direction;local=d
                else:kind=direction+'-to-neutral';local=d-max(0,entryLen-12)
            elif frame>=event['actionEndFrame']:
                kind='idle' if event.get('exitMode')=='hold-neutral' else 'neutral-to-'+direction;local=frame-event['actionEndFrame']
            elif event.get('rest'):
                d=frame-event['startFrame'];length=event['actionEndFrame']-event['startFrame']
                if event.get('posture')=='standing':kind='idle';local=d
                elif d<36:kind='sit-down';local=d
                elif d>=length-36:kind='stand-up';local=d-(length-36)
                else:kind='sit-idle';local=(d-36)%sum(f['durationFrames'] for f in motions[kind]['frames'])
            else:kind=event['motionId'];local=frame-event['startFrame']
            outputPhase='interaction'
        elif silent:
            active=None;kind='stop-'+direction;local=35;outputPhase='rest'
        else:
            active=None;outputPhase=phase
            if phase=='walk':
                kind='walk-'+direction;motion=motions[kind];duration=sum(f['durationFrames'] for f in motion['frames']);world=motion['cycleTravelPx']*scale;local=walkTime*speed/world*duration
                endpoint=right if direction=='right' else left
                delta=min(speed,abs(endpoint-x));x+=delta*(1 if direction=='right' else -1);walkTime+=delta/speed
                if abs(endpoint-x)<1e-6:phase='stop';phaseTime=0
            elif phase=='stop':
                kind='stop-'+direction;local=min(phaseTime,35);phaseTime+=1
                if phaseTime>=move['edgePauseFrames']:phase='turn';phaseTime=0
            else:
                kind='turn-left' if direction=='right' else 'turn-right';local=phaseTime;phaseTime+=1
                if phaseTime>=move['turnFrames']:direction='left' if direction=='right' else 'right';phase='walk';phaseTime=0;walkTime=0
        motion=motions[kind];sprite=select(motion,local,kind.startswith('walk-'));dx,dy=trajectory(motion,local);ax,ay=sprite['footAnchorPx']
        # Root remains stationary during all reactions and transitions; jump alone has y trajectory.
        frames.append({'visible':True,'x':x+dx,'footY':layout['footY']+dy,'scale':scale,'file':sprite['file'],'footAnchorPx':[ax,ay],'left':x+dx-ax*scale,'top':layout['footY']+dy-ay*scale,'opacity':min(1,(frame-first+1)/t['fadeInFrames']),'motionId':kind,'phase':outputPhase,'direction':direction,'silent':silent,'eventId':eventId})
    if adaptive:
        contact_runs(frames, motions, move['startX'], speed)
        for event in seated:
            m = motions[event['motionId']]
            for n in range(max(first, event['startFrame']), min(end, event['startFrame'] + event['durationFrames'])):
                local = n - event['startFrame']
                state = frames[n]
                if state['motionId'] != 'sit-idle':
                    raise ValueError('Seated reaction has no seated interval: ' + event['id'])
                dx, dy = trajectory(m, local)
                state.update(x=state['x'] + dx, footY=state['footY'] + dy,
                             motionId=m['id'], eventId=event['id'])
                set_sprite(state, select(m, local))
        speech = t['firstSpeechFrame']
        for n in range(max(0, speech), min(first, end)):
            state = dict(visible=True, x=move['startX'], footY=layout['footY'], scale=scale,
                         opacity=(n-speech+1)/max(1, t['fadeInFrames']), phase='entrance',
                         direction=move['initialDirection'], silent=False, eventId=None,
                         motionId='stop-' + move['initialDirection'])
            set_sprite(state, motions[state['motionId']]['frames'][-1])
            frames[n] = state
        for n in range(first, end):
            frames[n]['opacity'] = 1
    return frames

def state_at(ip,frame,fps=30):
    if frame<0 or frame>=ip['timing']['ctaStartFrame']:return {'visible':False}
    key=id(ip)
    if key not in _CACHE or _CACHE[key][0] is not ip:_CACHE[key]=(ip,compile_states(ip))
    return _CACHE[key][1][frame]
