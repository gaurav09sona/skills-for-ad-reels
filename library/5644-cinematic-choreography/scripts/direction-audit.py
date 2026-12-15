"""Create an unanswered, source-bound checklist for a second viewing."""
import argparse
import json
import re
from pathlib import Path


def seconds(value):
    result = 0
    for field in str(value).split(':'):
        result = result * 60 + float(field)
    return result


def audit(data, words):
    fps = data['fps']
    rows = []
    previous = 0
    for beat in data['beats']:
        frame = beat['start']
        flags = list(beat['flags'])
        if beat['boundary']:
            flags.append('Compare meaning, pose and camera motion before and after')
            if frame - previous < fps:
                flags.append('Short shot: new information or just an accent?')
            previous = frame
        if flags:
            rows.append(dict(start=frame, end=beat['end'], check=flags))
    tokens = [(round(seconds(a)*fps), round(seconds(b)*fps), t.strip()) for a, b, t in words]
    for i, (a, b, text) in enumerate(tokens):
        if a < 0 or b <= a or (i and a < tokens[i-1][0]):
            raise ValueError(f'Invalid timing at word {i+1}')
        if re.search(r'\b(watch|look|this|that|these|those|here|there|he|she|they)\b', text, re.I):
            rows.append(dict(start=a, end=b, cue=text, check=['Is the intended subject visible when named or indicated?']))
        if i and re.fullmatch(r'[ap]\.?m\.?[!?,.]*', text, re.I):
            start, end, number = tokens[i-1]
            if a-end <= fps*.5 and re.fullmatch(r'\d{1,2}(:\d\d)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve', number, re.I):
                rows.append(dict(start=start, end=b, cue=number+' '+text, check=['Inspect as one readable time expression']))
    return dict(sha256=data['sha256'], fps=fps, boundarySource=data['boundarySource'],
                timedTextProvided=bool(words), prompts=sorted(rows, key=lambda item:item['start']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inspection', type=Path)
    parser.add_argument('words', nargs='?', type=Path, help='JSON array of [start seconds, end seconds, text]')
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.inspection.read_text()),
                           json.loads(args.words.read_text()) if args.words else []), indent=2))
