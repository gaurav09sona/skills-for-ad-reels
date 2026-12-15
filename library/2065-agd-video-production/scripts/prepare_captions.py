#!/usr/bin/env python3
"""Validate final-timeline captions and write canonical JSON, SRT and a review report."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys


class CaptionError(ValueError):
    pass


def seconds(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CaptionError(f'{label} must be a finite number in seconds')
    try:
        value = float(value)
    except (ValueError, OverflowError) as exc:
        raise CaptionError(f'{label} must be a finite number in seconds') from exc
    if not math.isfinite(value) or value < 0:
        raise CaptionError(f'{label} must be finite and nonnegative')
    return value


def milliseconds(value):
    return int(math.floor(value * 1000 + 0.5))


def timestamp(value):
    ms = milliseconds(value)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


STAMP = r'(\d{2,}):([0-5]\d):([0-5]\d)[,.](\d{3})'
TIMING = re.compile(rf'^{STAMP}\s+-->\s+{STAMP}$')


def parse_srt(raw):
    cues = []
    for block in re.split(r'\n[ \t]*\n', raw.strip()):
        lines = block.splitlines()
        if len(lines) < 3 or not re.fullmatch(r'\d+', lines[0].strip()):
            raise CaptionError(f'SRT block {len(cues) + 1} needs an integer index, timestamp and text')
        match = TIMING.fullmatch(lines[1].strip())
        if not match:
            raise CaptionError(f'SRT block {len(cues) + 1} has an invalid timestamp')
        values = list(map(int, match.groups()))
        def at(i):
            h, m, s, ms = values[i:i + 4]
            return h * 3600 + m * 60 + s + ms / 1000
        cues.append({'id': f'c{len(cues) + 1:04d}', 'start': at(0), 'end': at(4),
                     'text': '\n'.join(lines[2:]).strip()})
    return cues


def read_input(path, fmt, duration):
    raw = path.read_text(encoding='utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    if fmt == 'srt':
        return parse_srt(raw)
    def invalid_constant(value):
        raise CaptionError(f'JSON contains non-finite constant {value}')
    data = json.loads(raw, parse_constant=invalid_constant)
    if not isinstance(data, dict) or set(data) - {'schema_version', 'timebase', 'duration', 'cues'}:
        raise CaptionError('JSON must be an object with timebase, cues, optional schema_version and duration')
    if data.get('timebase') != 'timeline':
        raise CaptionError('JSON timebase must be timeline; map source times to the final edit first')
    if 'schema_version' in data and (isinstance(data['schema_version'], bool) or data['schema_version'] != 1):
        raise CaptionError('schema_version must be 1')
    if 'duration' in data and abs(seconds(data['duration'], 'duration') - duration) > 1e-6:
        raise CaptionError('JSON duration differs from --duration')
    if not isinstance(data.get('cues'), list):
        raise CaptionError('JSON cues must be an array')
    return data['cues']


def validate_cues(cues, duration):
    if not cues:
        raise CaptionError('no captions; omit this helper for an intentionally captionless film')
    allowed = {'id', 'start', 'end', 'text', 'source_id', 'source_start', 'source_end',
               'original_text', 'translation_text', 'alignment'}
    normalized, warnings, ids = [], [], set()
    prev_end, prev_ms = 0.0, 0
    for index, cue in enumerate(cues, 1):
        label = f'cue {index}'
        if not isinstance(cue, dict) or set(cue) - allowed:
            raise CaptionError(f'{label} must be an object with supported caption fields')
        start = seconds(cue.get('start'), f'{label}.start')
        end = seconds(cue.get('end'), f'{label}.end')
        if end <= start or end > duration + 1e-9:
            raise CaptionError(f'{label} must satisfy 0 <= start < end <= final duration')
        if index > 1 and start < prev_end - 1e-9:
            raise CaptionError(f'{label} overlaps the previous cue or is out of order')
        start_ms, end_ms = milliseconds(start), milliseconds(end)
        if end_ms <= start_ms or (index > 1 and start_ms < prev_ms):
            raise CaptionError(f'{label} collapses or overlaps after SRT millisecond rounding')
        text = cue.get('text')
        if not isinstance(text, str) or not text.strip():
            raise CaptionError(f'{label}.text must be nonempty text')
        text = text.strip().replace('\r\n', '\n').replace('\r', '\n')
        if re.search(r'\n[ \t]*\n', text) or any(ord(c) < 32 and c not in '\n\t' for c in text):
            raise CaptionError(f'{label}.text contains a blank line or unsupported control character')
        cue_id = cue.get('id', f'c{index:04d}')
        if not isinstance(cue_id, str) or not cue_id.strip() or cue_id in ids:
            raise CaptionError(f'{label}.id must be unique nonempty text')
        ids.add(cue_id)
        item = {'id': cue_id, 'start': start, 'end': end, 'text': text}
        for key in ['source_id', 'original_text', 'translation_text', 'alignment']:
            if key in cue:
                if not isinstance(cue[key], str) or not cue[key].strip():
                    raise CaptionError(f'{label}.{key} must be nonempty text')
                item[key] = cue[key]
        source_keys = {'source_id', 'source_start', 'source_end'} & set(cue)
        if source_keys:
            if source_keys != {'source_id', 'source_start', 'source_end'}:
                raise CaptionError(f'{label} source times need source_id, source_start and source_end')
            a = seconds(cue['source_start'], f'{label}.source_start')
            b = seconds(cue['source_end'], f'{label}.source_end')
            if b <= a:
                raise CaptionError(f'{label}.source_end must exceed source_start')
            item.update(source_start=a, source_end=b)
        lines = text.splitlines()
        if len(lines) > 2:
            warnings.append({'cue': cue_id, 'kind': 'more_than_two_lines', 'value': len(lines)})
        if end - start < .5:
            warnings.append({'cue': cue_id, 'kind': 'short_display', 'seconds': round(end - start, 4)})
        normalized.append(item)
        prev_end, prev_ms = end, end_ms
    return normalized, warnings


def new_output(path):
    path = path.expanduser()
    if path.exists() or path.is_symlink():
        raise CaptionError('output already exists; choose a new directory to preserve prior evidence')
    path = path.resolve()
    for parent in path.parents:
        if (parent / 'motion-project.json').exists() or (parent.name == 'projects' and parent.parent.name.lower() == 'opendesign'):
            raise CaptionError('output must be outside a managed engine project; import the resulting captions')
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file', type=Path, help='captions already mapped to the final timeline')
    ap.add_argument('--format', required=True, choices=['json', 'srt'])
    ap.add_argument('--duration', required=True, type=float, help='final film duration in seconds')
    ap.add_argument('--out', required=True, type=Path, help='new local output directory')
    args = ap.parse_args()
    try:
        duration = seconds(args.duration, '--duration')
        if duration <= 0:
            raise CaptionError('--duration must be positive')
        source = args.file.expanduser().resolve()
        if not source.is_file():
            raise CaptionError('input file does not exist')
        out = new_output(args.out)
        cues, warnings = validate_cues(read_input(source, args.format, duration), duration)
        payload = {'schema_version': 1, 'timebase': 'timeline', 'duration': duration, 'cues': cues}
        srt = '\n\n'.join(f'{i}\n{timestamp(c["start"])} --> {timestamp(c["end"])}\n{c["text"]}'
                            for i, c in enumerate(cues, 1)) + '\n'
        # Validate the actual serialized timebase too, before creating any output.
        validate_cues(parse_srt(srt), math.ceil(duration * 1000) / 1000)
        report = {'status': 'passed', 'scope': 'caption_structure_and_timing', 'source': str(source),
                  'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                  'duration': duration, 'cue_count': len(cues), 'warnings': warnings,
                  'text_accuracy': 'not_reviewed', 'translation_accuracy': 'not_reviewed',
                  'lip_sync': 'not_reviewed', 'visual_safe_area': 'not_reviewed',
                  'outputs': ['captions.json', 'captions.srt', 'caption-review.json']}
        out.mkdir(parents=True, exist_ok=False)
        for name, value in [('captions.json', payload), ('caption-review.json', report)]:
            (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
        (out / 'captions.srt').write_text(srt, encoding='utf-8')
        print(json.dumps({'output': str(out), **report}, ensure_ascii=False, allow_nan=False))
        return 0
    except (CaptionError, OSError, ValueError, OverflowError) as exc:
        print(f'caption error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
