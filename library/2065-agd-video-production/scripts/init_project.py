#!/usr/bin/env python3
"""Create a local video work folder, never a managed engine project or a post."""
import argparse
import json
import re
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--title', required=True)
    ap.add_argument('--version', default='V1.0')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--ratio', choices=['9:16', '16:9', '1:1', '3:4'], default='9:16')
    ap.add_argument('--engine', choices=['auto', 'hyperframes', 'openmotion'], default='auto',
                    help='reuse the existing engine; auto leaves a new workspace unbound')
    args = ap.parse_args()
    out = args.out.expanduser().absolute()
    if not re.fullmatch(r'V\d+\.\d+', args.version):
        ap.error('version must be Vx.x')
    if not args.title.strip() or not 1 <= args.fps <= 120:
        ap.error('title must be nonempty; fps must be 1..120')
    if out.exists() or out.is_symlink():
        ap.error('output already exists; use the existing project or choose a new directory')
    for parent in [out, *out.parents]:
        if (parent / 'motion-project.json').exists() or (parent.name == 'projects' and parent.parent.name.lower() == 'opendesign'):
            ap.error('output must be outside a managed/editable engine project')
    profile = json.loads((Path(__file__).resolve().parents[1] / 'assets/profile.json').read_text())
    sizes = {'9:16': (1080, 1920), '16:9': (1920, 1080), '1:1': (1080, 1080), '3:4': (1080, 1440)}
    width, height = sizes[args.ratio]
    out.mkdir(parents=True)
    for folder in ['素材/原始', '素材/对白', '素材/配乐', '素材/音效', '素材/字幕', '工程', f'交付/{args.version}']:
        (out / folder).mkdir(parents=True)
    payloads = {
        'brief.json': {'title': args.title.strip(), 'version': args.version,
                       'canvas': {'ratio': args.ratio, 'width': width, 'height': height, 'fps': args.fps},
                       'duration': None, 'accepted_preferences': profile['creative_defaults'],
                       'current_overrides': {}, 'user_acceptance': {'version': None, 'accepted': False}},
        'sources.json': {'sources': []},
        'edit-plan.json': {'status': 'needs_source_binding', 'hook': None, 'scenes': [],
                           'dialogue_end': None, 'ending': None, 'captions': []},
        'caption-plan.json': {'status': 'needs_source_binding', 'source_transcripts': [],
                              'time_unit': 'seconds', 'final_timeline_captions': None,
                              'source_to_timeline_mapping': 'edit-plan.json scenes; copied hooks map independently',
                              'wording_review': 'not_run', 'translation_review': 'not_run',
                              'timing_review': 'not_run', 'mobile_visual_review': 'not_run'},
        'audio-plan.json': {'duration': None, 'sample_rate': 48000, 'delay_rounding': 'sample',
                            'dialogue': [], 'music': None, 'sfx': []},
        'publish-ledger.json': {'requested_now': False, 'authorization_basis': None,
                               'preferred_platforms': profile['publishing_preferences']['platforms_when_user_requests_last_distribution'],
                               'source_video': None, 'cover': None, 'platforms': {}},
        '工程/engine-binding.json': {'provider': args.engine, 'project_id': None, 'version_id': None,
                                   'revision': None, 'export_job_id': None},
        '交付/' + args.version + '/review.json': {'file': None, 'sha256': None, 'engine_version': None,
                                                'technical': 'not_run', 'caption_semantics': 'not_run',
                                                'caption_timing': 'not_run', 'visual': 'not_run',
                                                'playback': 'not_run', 'subjective_listening': 'not_run',
                                                'user_acceptance': 'not_run'}
    }
    for rel, payload in payloads.items():
        (out / rel).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'workspace': str(out), 'files': list(payloads), 'engine_project_created': False,
                      'published': False}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
