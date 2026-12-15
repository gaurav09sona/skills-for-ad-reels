#!/usr/bin/env python3
import json, subprocess, sys, tempfile
from pathlib import Path
SCRIPT = Path(__file__).with_name('camera_language_gate.py')


def run(obj):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)/'m.json'
        p.write_text(json.dumps(obj), encoding='utf-8')
        cp = subprocess.run([sys.executable, str(SCRIPT), str(p)], capture_output=True, text=True)
        return cp.returncode, cp.stdout + cp.stderr


def main():
    ok = {
        'shots':[{'shot_type':'full','purpose':'show walk','camera':{'mode':'locked','anchor_target':'farmhouse_yard','max_translation_per_second':0.0,'max_rotation_deg_per_second':0.0}},
                 {'shot_type':'medium','purpose':'show fishing action','camera':{'mode':'follow-soft','anchor_target':'fishing_zone','follow_subject':'hero_root','damping':0.18,'dead_zone':0.12,'max_translation_per_second':1.0,'max_rotation_deg_per_second':20}}]
    }
    rc, out = run(ok)
    assert rc == 0, out
    bad = {'shots':[{'shot_type':'full','purpose':'show walk','camera':{'mode':'follow-soft','anchor_target':'heroHead','follow_subject':'hero_right_hand','damping':'oops'}}]}
    rc, out = run(bad)
    assert rc == 1 and 'high-frequency part' in out and 'invalid damping' in out, out
    print('camera_language_gate tests passed')


if __name__ == '__main__':
    main()
