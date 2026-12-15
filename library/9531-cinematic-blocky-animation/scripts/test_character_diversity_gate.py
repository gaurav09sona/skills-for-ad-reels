#!/usr/bin/env python3
import json, subprocess, sys, tempfile
from pathlib import Path
SCRIPT = Path(__file__).with_name('character_diversity_gate.py')

def run(obj, *options):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'chars.json'
        p.write_text(json.dumps(obj), encoding='utf-8')
        cp=subprocess.run([sys.executable, str(SCRIPT), str(p), *options], capture_output=True, text=True)
        return cp.returncode, cp.stdout+cp.stderr

def main():
    ok={'characters':[
        {'family_id':'CF-CH-B','expressions':['neutral','happy_smile','surprised'],'wardrobe':{'top':'hoodie','lower':'shorts','footwear':'sneakers'}},
        {'family_id':'CF-AD-F','expressions':['neutral','angry','worried'],'wardrobe':{'top':'blouse','lower':'skirt','footwear':'flats'}},
        {'family_id':'CF-ELD','expressions':['neutral','sleepy','panic'],'wardrobe':{'top':'cardigan','lower':'pants','footwear':'sandals'}}]}
    rc,out=run(ok); assert rc==0,out
    bad={'characters':[{'family_id':'CF-TEEN','expressions':['neutral'],'wardrobe':{'top':'jacket'}}]}
    rc,out=run(bad); assert rc==1 and 'not enough family diversity' in out and 'at least 3 distinct expressions' in out, out
    rc,out=run({'characters':ok['characters'][:1]}, '--project-cast')
    assert rc==0,out
    repeated=dict(ok['characters'][0], expressions=['neutral','neutral','neutral'])
    rc,out=run({'characters':[repeated]}, '--project-cast')
    assert rc==1 and 'distinct expressions' in out,out
    print('character_diversity_gate tests passed')

if __name__=='__main__':
    main()

