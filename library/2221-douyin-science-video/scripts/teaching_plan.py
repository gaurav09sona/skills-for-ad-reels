"""Check authored teaching deadlines and speech triggers, without judging semantics."""
import math
import unicodedata

def timed_phrase_frames(phrase, source_start, characters, fps, context):
    """One timing calculation for authored windows and actual completion checks."""
    timed = []
    for offset, char in enumerate(phrase):
        i = source_start + offset
        if char.isspace() or unicodedata.category(char).startswith('P'):
            continue
        matches = [c for c in characters if c.get('sourceTextRange') == [i, i + 1]]
        if len(matches) != 1:
            raise ValueError(f'{context}: missing or duplicate timed character at {i}')
        item = matches[0]
        start, end = item.get('startSec'), item.get('endSec')
        if (any(type(t) not in (int, float) or not math.isfinite(t) for t in (start, end))
                or start < 0 or end <= start
                or item.get('alignmentStatus') in ('unresolved', 'low-confidence', 'invalid', 'compressed')
                or (item.get('score') == 0 and item.get('alignmentStatus') != 'manual-user-time-correction')):
            raise ValueError(f'{context}: unreliable character timing at {i}')
        actual = item.get('sourceText', item.get('text'))
        if actual != char:
            raise ValueError(f'{context}: timed character differs from source at {i}')
        if timed and start < timed[-1][1] - 1e-6:
            raise ValueError(f'{context}: nonmonotonic character timing')
        timed.append((start, end))
    if not timed:
        raise ValueError(f'{context}: source range has no spoken character')
    return math.floor(timed[0][0] * fps + 1e-6), math.ceil(timed[-1][1] * fps - 1e-6)

def guide_target_frame(annotation, character_document, fps=30):
    anchor = annotation.get('speechAnchor', {})
    bounds = anchor.get('sourceTextRange')
    phrase = anchor.get('sourcePhrase')
    if (not isinstance(bounds, list) or len(bounds) != 2
            or any(type(v) is not int for v in bounds) or bounds[0] < 0
            or not isinstance(phrase, str) or len(phrase) != bounds[1] - bounds[0]):
        raise ValueError('guide completion requires exact speech anchor range/phrase')
    if character_document.get('unresolvedIssues'):
        raise ValueError('guide completion cannot use unresolved character timing')
    return timed_phrase_frames(phrase, bounds[0], character_document['characters'], fps, annotation['id'])[0]


def guide_words(text):
    # Formatting punctuation may differ, but words, numbers and units may not.
    punctuation = set('，。？！；：、…—“”‘’（）【】《》〈〉')
    return ''.join(c for c in text if not c.isspace() and c not in punctuation)


def validate_teaching_plan(manifest, captions, source_text=None, character_document=None):
    version = manifest.get('teachingPlanVersion')
    if version is None:
        return
    if version not in (1, 2, 3) or not captions:
        raise ValueError('teachingPlanVersion must be 1, 2 or 3 with real captions')
    cues = {c['id']: c for c in captions['cues']}
    cue_order = {c['id']: i for i, c in enumerate(captions['cues'])}
    if version in (2, 3):
        if not isinstance(source_text, str) or not source_text or not isinstance(character_document, dict):
            raise ValueError('teachingPlanVersion>=2 requires narration source and character timeline')
        if character_document.get('unresolvedIssues'):
            raise ValueError('character timeline has unresolved timing issues')
        characters = character_document.get('characters')
        if not isinstance(characters, list) or not characters or any(not isinstance(c, dict) for c in characters):
            raise ValueError('character timeline requires timed characters')
        fps = captions.get('fps', 30)
        if version == 3 and fps != 30:
            raise ValueError('teachingPlanVersion=3 requires 30fps completion timing')
        if type(fps) is not int or fps <= 0:
            raise ValueError('invalid character timeline fps')

    def source_range(value, context):
        if (not isinstance(value, list) or len(value) != 2
                or any(type(x) is not int for x in value)
                or not 0 <= value[0] < value[1] <= len(source_text)):
            raise ValueError(f'{context}: invalid source text range')
        return value

    def range_in_cues(value, ids, context):
        a, b = source_range(value, context)
        ranges = [cues[c].get('sourceTextRange') for c in ids]
        if any(not isinstance(r, list) or len(r) != 2 for r in ranges):
            raise ValueError(f'{context}: cues require source text ranges')
        # Every source character must belong to a cited cue; no skipped cue envelope.
        if any(not any(r[0] <= i < r[1] for r in ranges) for i in range(a, b)):
            raise ValueError(f'{context}: source range outside cited cues')
        return a, b

    def spoken_range(value, context):
        a, b = source_range(value, context)
        return timed_phrase_frames(source_text[a:b], a, characters, fps, context)

    def consecutive(ids, context):
        if not ids or any(c not in cues for c in ids):
            raise ValueError(f'{context}: unknown or missing speech cues')
        indices = [cue_order[c] for c in ids]
        if indices != list(range(indices[0], indices[0] + len(indices))):
            raise ValueError(f'{context}: speech cues must be consecutive and ordered')
        if any(cues[a]['endFrame'] < cues[b]['startFrame'] for a, b in zip(ids, ids[1:])):
            raise ValueError(f'{context}: speech window crosses an independent silent gap')

    covered = set()
    for panel in manifest['comicPanels']:
        if panel['presentation'] != 'draw-on':
            continue
        plan = panel['drawPlan']; origin = panel['startFrame']
        regions = {r['id']: r['semanticObjectId'] for r in plan['regions']}
        objects = set(regions.values())
        annotations = {a['id']: a for a in plan['annotations']}
        known = objects | set(annotations)
        units = {}
        deadlines = {}
        owners = {}
        setup_windows = {}
        for unit in plan.get('teachingUnits', []):
            uid = unit.get('id')
            if not uid or uid in units or not unit.get('purpose', '').strip():
                raise ValueError('teaching unit requires unique id and purpose')
            units[uid] = unit
            ids = unit.get('semanticCueIds', [])
            if not ids or any(c not in cues or c in covered for c in ids):
                raise ValueError(f'{uid}: teaching cues must be known and uniquely assigned')
            if any(cues[c]['startFrame'] < origin or cues[c]['endFrame'] > panel['endFrame'] for c in ids):
                raise ValueError(f'{uid}: teaching cue outside panel')
            covered.update(ids)
            if not unit.get('focusIds') or any(x not in known for x in unit['focusIds']):
                raise ValueError(f'{uid}: unknown or missing teaching focus')
            if any(c not in ids for c in unit.get('setupCueIds', [])):
                raise ValueError(f'{uid}: setup cues outside teaching unit')
            for ready in unit.get('readyObjects', []):
                oid, frame, cid = ready.get('objectId'), ready.get('byFrame'), ready.get('forCueId')
                if oid not in objects or oid in deadlines or cid not in ids or type(frame) is not int:
                    raise ValueError(f'{uid}: invalid object readiness contract')
                if not origin <= frame <= cues[cid]['endFrame']:
                    raise ValueError(f'{uid}: object deadline is later than its explanation')
                if version in (2, 3):
                    setup = ready.get('setupSourceTextRange')
                    required = ready.get('requiredSourceTextRange')
                    range_in_cues(setup, unit.get('setupCueIds', []), oid)
                    range_in_cues(required, [cid], oid)
                    setup_ids = [c for c in unit['setupCueIds']
                                 if cues[c]['sourceTextRange'][0] < setup[1]
                                 and cues[c]['sourceTextRange'][1] > setup[0]]
                    consecutive(setup_ids, oid)
                    first, last = spoken_range(setup, oid)
                    needed, _ = spoken_range(required, oid)
                    if setup[1] > required[0] or not origin - 1 <= first < last <= panel['endFrame']:
                        raise ValueError(f'{oid}: setup must precede its required explanation')
                    if frame > needed:
                        raise ValueError(f'{oid}: object deadline must precede first required speech')
                    setup_windows[oid] = (max(first, origin), min(last, frame))
                deadlines[oid] = frame; owners[oid] = uid
        if set(deadlines) != objects:
            raise ValueError(f'{panel["id"]}: every object needs an authored readiness deadline')
        done = {}; begun = {}; annotation_done = {}
        for event in plan['events']:
            end = origin + event['endFrame']
            if event['kind'] == 'reveal':
                oid = regions[event['targetIds'][0]]
                begun[oid] = min(begun.get(oid, origin + event['startFrame']), origin + event['startFrame'])
                done[oid] = max(done.get(oid, 0), end)
            elif event['kind'] == 'annotate':
                aid = event['targetIds'][0]
                if aid in annotation_done:
                    raise ValueError(f'{aid}: duplicated annotation')
                annotation_done[aid] = end
        if set(annotation_done) != set(annotations):
            raise ValueError('every annotation needs exactly one event')
        for oid, deadline in deadlines.items():
            if oid not in done or done[oid] > deadline:
                raise ValueError(f'{oid}: object not ready by authored deadline')

        def completed(target, start):
            if target in regions:
                return done[regions[target]] <= start
            return target in annotation_done and annotation_done[target] <= start

        for event in plan['events']:
            ids = event['semanticCueIds']
            if not ids:
                continue
            uid = event.get('teachingUnitId'); unit = units.get(uid)
            if unit is None or any(c not in unit['semanticCueIds'] for c in ids) or not event.get('teachingIntent', '').strip():
                raise ValueError(f'{event["id"]}: missing or mismatched teaching intent/unit')
            start, end = origin + event['startFrame'], origin + event['endFrame']
            kind = event['kind']
            if kind == 'reveal':
                oid = regions[event['targetIds'][0]]
                if owners[oid] != uid or any(c not in unit['setupCueIds'] for c in ids):
                    raise ValueError(f'{oid}: drawing outside authored setup cues')
                if version in (2, 3):
                    consecutive(ids, oid)
                    a, b = setup_windows[oid]
                    if not a <= start < end <= b:
                        raise ValueError(f'{oid}: drawing outside source-bound setup window')
            elif kind == 'annotate':
                annotation = annotations[event['targetIds'][0]]
                anchor = annotation.get('speechAnchor', {})
                cid = anchor.get('cueId'); cue = cues.get(cid)
                a, b = anchor.get('startFrame'), anchor.get('endFrame')
                phrase = anchor.get('sourcePhrase')
                if version == 1:
                    if cue is None or ids != [cid] or not isinstance(phrase, str) or not phrase or phrase not in cue['text']:
                        raise ValueError(f'{annotation["id"]}: speech anchor does not match the trigger cue')
                    if type(a) is not int or type(b) is not int or not cue['startFrame'] <= a <= start < end <= b <= cue['endFrame']:
                        raise ValueError(f'{annotation["id"]}: annotation outside authored speech window')
                else:
                    aid = annotation['id']
                    anchor_ids = anchor.get('cueIds', [])
                    consecutive(anchor_ids, aid)
                    if (version == 2 and ids != anchor_ids) or any(c not in unit['semanticCueIds'] for c in anchor_ids):
                        raise ValueError(f'{aid}: speech anchor does not match event cues')
                    x, y = range_in_cues(anchor.get('sourceTextRange'), [anchor_ids[0]] if version == 2 else anchor_ids, aid)
                    if phrase != source_text[x:y]:
                        raise ValueError(f'{aid}: speech anchor phrase differs from source range')
                    trigger_start, trigger_end = spoken_range([x, y], aid)
                    if version == 2:
                        if not trigger_start - 1 <= start <= trigger_end:
                            raise ValueError(f'{aid}: writing must start during spoken trigger (one-frame tolerance)')
                        if (type(a) is not int or type(b) is not int
                                or not cues[anchor_ids[0]]['startFrame'] <= a <= start < end <= b <= cues[anchor_ids[-1]]['endFrame']):
                            raise ValueError(f'{aid}: annotation outside authored speech window')
                    else:
                        consecutive(ids, aid)
                        if (type(a) is not int or type(b) is not int
                                or not cues[anchor_ids[0]]['startFrame'] <= a <= trigger_start < trigger_end <= b <= cues[anchor_ids[-1]]['endFrame']):
                            raise ValueError(f'{aid}: invalid corresponding speech window')
                        prep = anchor.get('preparationSourceTextRange')
                        pa, pb = range_in_cues(prep, ids, aid)
                        if pb > x or guide_words(source_text[pb:x]):
                            raise ValueError(f'{aid}: writing preparation must immediately precede corresponding speech')
                        prep_ids = [c for c in ids if cues[c]['sourceTextRange'][0] < pb
                                    and cues[c]['sourceTextRange'][1] > pa]
                        consecutive(prep_ids, aid)
                        prep_start, _ = spoken_range(prep, aid)
                        if not max(origin, prep_start) <= start < end:
                            raise ValueError(f'{aid}: writing outside source-bound preparation window')
                        # Half-open event end: the last displayed drawing frame is end-1.
                        if annotation.get('bindsTextId'):
                            bound = annotations.get(annotation['bindsTextId'])
                            if not bound or bound.get('kind') != 'text' or bound.get('speechAnchor') != anchor:
                                raise ValueError(f'{aid}: leader must share its text speech/preparation anchor')
                            if end > trigger_start + 1:
                                raise ValueError(f'{aid}: leader ends after corresponding speech')
                        elif not trigger_start - 1 <= end - 1 <= trigger_start:
                            raise ValueError(f'{aid}: writing must complete at corresponding speech start (at most one frame early)')
                        if annotation.get('kind') == 'text':
                            ranges = annotation.get('textSourceRanges')
                            if not isinstance(ranges, list) or not ranges:
                                raise ValueError(f'{aid}: textSourceRanges required for original-word guidance')
                            fragments = []; previous_end = 0; corresponding_word = False
                            for value in ranges:
                                left, right = range_in_cues(value, unit['semanticCueIds'], aid)
                                if right > y or left < previous_end:
                                    raise ValueError(f'{aid}: guide word ranges must be ordered and cannot use future speech')
                                corresponding_word |= left < y and right > x
                                for protected in captions.get('protectedSourceRanges', []):
                                    protected_left, protected_right = source_range(protected.get('sourceTextRange'), aid)
                                    if protected_left < left < protected_right or protected_left < right < protected_right:
                                        raise ValueError(f'{aid}: guide word range splits a protected term/number/unit')
                                fragments.append(source_text[left:right]); previous_end = right
                            if not corresponding_word:
                                raise ValueError(f'{aid}: guide words must include the corresponding speech occurrence')
                            approved = annotation.get('userApprovedText')
                            if approved is not None:
                                if (not isinstance(approved, dict) or approved.get('text') != annotation.get('text')
                                        or approved.get('approvedBy') != 'user'
                                        or not isinstance(approved.get('approvalContext'), str)
                                        or not approved['approvalContext'].strip()
                                        or not guide_words(annotation.get('text', ''))):
                                    raise ValueError(f'{aid}: invalid user-approved guide text')
                            elif not guide_words(annotation.get('text', '')) or guide_words(annotation['text']) != guide_words(''.join(fragments)):
                                raise ValueError(f'{aid}: guide text differs from its original-word ranges')
                    mode = anchor.get('revealMode', 'synchronous')
                    if mode not in ('synchronous', 'delayed'):
                        raise ValueError(f'{aid}: unknown speech anchor reveal mode')
                    reason = anchor.get('revealReason')
                    if mode == 'delayed' and (not isinstance(reason, str) or not reason.strip()):
                        raise ValueError(f'{aid}: delayed reveal requires revealReason')
                if any(not completed(t, start) for t in annotation['subjectIds']):
                    raise ValueError(f'{annotation["id"]}: writing before complete subject')
                if any(begun[o] < end and done[o] > start for o in objects):
                    raise ValueError(f'{annotation["id"]}: annotation interrupts an unfinished drawing')
            elif kind in ('point', 'hold'):
                reason = event.get('pointReason' if kind == 'point' else 'holdReason', '')
                if not reason.strip() or not event['targetIds'] or any(not completed(t, start) for t in event['targetIds']):
                    raise ValueError(f'{event["id"]}: explanation requires completed focus and reason')
                focus = {regions.get(t, t) for t in event['targetIds']}
                if not focus <= set(unit['focusIds']):
                    raise ValueError(f'{event["id"]}: explanation target outside teaching focus')
    if covered != set(cues):
        raise ValueError('every voiced cue must belong to one teaching unit')
