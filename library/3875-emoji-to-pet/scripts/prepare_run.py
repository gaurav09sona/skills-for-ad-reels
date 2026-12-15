#!/usr/bin/env python3
"""Prepare text prompts and a pending journal; never generates images."""
import argparse
import json
from pathlib import Path

ROWS = [
    ('idle', 6, 'Resting, breathing and blinking; return smoothly to the first pose.'),
    ('running-right', 8, 'Face screen-right, alternating feet; keep scale and landing baseline stable.'),
    ('running-left', 8, 'Face screen-left, alternating feet; match the rightward baseline and scale.'),
    ('waving', 4, 'Raise, wave and lower a limb or wing; return to the starting pose.'),
    ('jumping', 5, 'Crouch, take off, apex, land and recover; do not fake the jump by resizing.'),
    ('failed', 8, 'A dejected reaction with distinct ordered poses and a coherent recovery.'),
    ('waiting', 6, 'Wait attentively with small glances and blinking; do not run.'),
    ('running', 6, 'Focused standing work/processing reaction, not directional foot-running.'),
    ('review', 6, 'Thoughtful inspection and return to neutral; retain body proportions.'),
]

def prepare(name, seed, output):
    output.mkdir(parents=True, exist_ok=False)
    prompts = output / 'prompts'
    prompts.mkdir()
    (prompts / '00-base.md').write_text(
        f'# Base character: {name}\n\nSeed: {seed}\n\n'
        'Attach the approved subject reference, if one exists. Generate one complete '
        'desktop character inspired by the seed. Preserve approved silhouette, palette '
        'and mood without copying platform artwork exactly. Keep face and feet readable, '
        'body complete, generous padding, a flat removable background color absent from '
        'the character. No scenery, text, ground shadow or detached effects. Generate '
        'only the base, not an atlas. Return original base.png for identity approval.\n', encoding='utf-8')
    rows = []
    for index, (state, count, action) in enumerate(ROWS):
        filename = f'prompts/{index+1:02d}-{state}.md'
        (output / filename).write_text(
            f'# {name}: {state}\n\n'
            'Attach the approved base image as identity reference; attach the matching '
            'layout guide if available. Do not send this request before base approval.\n\n'
            f'Generate {count} distinct ordered full-body poses, left to right, in one '
            f'horizontal strip. Action: {action} Preserve the attached character identity, '
            'colors, materials and proportions. Keep a consistent scale, clear separation '
            'and edge padding. No clipping, overlapping poses, guide marks, text, scenery '
            'or detached effects. Use a flat background color chosen after inspecting '
            'the base and absent from its palette. Do not generate the entire atlas. '
            f'Return original {state}.png. Exact cell geometry will be checked and '
            'processed afterwards, not assumed from this generation.\n', encoding='utf-8')
        rows.append(dict(state=state, row=index, frames=count, prompt=filename,
                         source=None, status='pending', evidence=[]))
    journal = dict(schema_version=1, name=name, seed=seed, target='legacy-8x9',
                   atlas=dict(columns=8, rows=9, cell_width=192, cell_height=208),
                   base=dict(path=None, status='pending', evidence=[]), rows=rows,
                   processing=dict(status='pending'), validation=dict(status='pending'),
                   preview=dict(status='pending'), export=dict(status='pending'),
                   rights='unconfirmed', decisions=[],
                   next_action='Inspect the reference and adapt the base prompt; await the original image.')
    (output / 'run.json').write_text(json.dumps(journal, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('Prepared text prompts and pending journal. No images generated.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--seed', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if not args.name.strip() or not args.seed.strip():
        parser.error('Name and seed must not be empty.')
    try:
        prepare(args.name, args.seed, args.output)
    except FileExistsError:
        parser.exit(2, 'Output exists; choose a new directory. Existing runs are protected.\n')
