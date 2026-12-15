#!/usr/bin/env python3
"""Heuristic validator for cinematic camera language in manifest-style JSON files.
This does not prove a shot is cinematic; it flags common anti-patterns.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path

ALLOWED_MODES = {"locked","dolly","pan","tilt","follow-soft","action-track","reveal","orbit-deliberate","static"}
BAD_PATTERNS = {"head","eye","pupil","hand","wrist","arm","leg","foot"}


def load(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def iter_shots(data):
    if isinstance(data, dict):
        if isinstance(data.get('shots'), list):
            return data['shots']
        if isinstance(data.get('timeline'), dict) and isinstance(data['timeline'].get('shots'), list):
            return data['timeline']['shots']
    raise ValueError('No shots array found. Expected top-level shots or timeline.shots')


def has_body_part(name):
    spaced = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
    return bool(BAD_PATTERNS.intersection(re.findall(r"[a-z]+", spaced.lower())))


def validate_shot(i, shot):
    errs=[]; warns=[]
    if not isinstance(shot, dict) or not isinstance(shot.get("camera", {}), dict):
        return ["shot and camera must be objects"], []
    cam = shot.get("camera", {})
    mode = cam.get('mode') or shot.get('camera_mode')
    if mode is None:
        warns.append('missing camera mode')
    elif mode not in ALLOWED_MODES:
        errs.append(f'invalid camera mode: {mode}')
    target = str(cam.get('anchor_target') or cam.get('target') or '')
    follow = str(cam.get('follow_subject') or cam.get('follow') or '')
    if has_body_part(target):
        errs.append(f'camera target references high-frequency part: {target}')
    if has_body_part(follow):
        errs.append(f'follow subject references high-frequency part: {follow}')
    if mode == 'action-track':
        if not target.strip():
            errs.append('action-track needs an anchor_target or target')
        if not str(cam.get('handoff') or '').strip():
            errs.append('describe the action-track handoff or landing')
    damping = cam.get('damping')
    if mode == 'follow-soft':
        if damping is None:
            warns.append('follow-soft missing damping')
        else:
            try:
                damping = float(damping)
                if not (0.02 <= damping <= 0.9):
                    warns.append(f'unusual damping {damping}; expected 0.02..0.9')
            except Exception:
                errs.append(f'invalid damping {damping!r}')
    if mode in {'locked','static'} and any(k in cam for k in ('follow_subject','follow')):
        warns.append('locked/static shot includes follow target')
    max_t = cam.get('max_translation_per_second')
    max_r = cam.get('max_rotation_deg_per_second')
    if max_t is not None:
        try:
            if float(max_t) > 2.5 and mode!='action-track':
                warns.append(f'max translation/sec {max_t} may feel too active for simple cinematic comedy')
        except Exception:
            errs.append(f'invalid max_translation_per_second {max_t!r}')
    if max_r is not None:
        try:
            if float(max_r) > 80 and mode!='action-track':
                warns.append(f'max rotation/sec {max_r} may feel twitchy')
        except Exception:
            errs.append(f'invalid max_rotation_deg_per_second {max_r!r}')
    purpose = shot.get('purpose')
    if not purpose:
        warns.append('missing shot purpose')
    shot_type = shot.get('shot_type')
    if not shot_type:
        warns.append('missing shot_type')
    return errs, warns


def main(argv):
    if len(argv) != 2:
        print('Usage: camera_language_gate.py <manifest.json>', file=sys.stderr)
        return 2
    data = load(Path(argv[1]))
    shots = iter_shots(data)
    total_errs=[]; total_warns=[]
    for i, shot in enumerate(shots, start=1):
        errs, warns = validate_shot(i, shot)
        for e in errs: total_errs.append(f'shot {i}: {e}')
        for w in warns: total_warns.append(f'shot {i}: {w}')
    if total_warns:
        print('WARNINGS:')
        for w in total_warns: print('-', w)
    if total_errs:
        print('ERRORS:')
        for e in total_errs: print('-', e)
        return 1
    print(f'Camera language gate passed with {len(total_warns)} warning(s).')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
