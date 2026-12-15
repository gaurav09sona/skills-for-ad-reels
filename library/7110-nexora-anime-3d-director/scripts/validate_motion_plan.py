#!/usr/bin/env python3
"""Validate NEXORA's time-based motion plan before frame rendering."""
import argparse, json
from pathlib import Path
ACTIONS={"idle","walk","run","sprint","turn","reach","point","wave","cast","spellcast","jump","jump_attack","crouch","kneel","sit","fly","levitate","fall","dance","guard","block","dodge","parry","jab","cross","hook","uppercut","punch","kick","roundhouse","sweep","slash","sword_slash","thrust","sword_thrust","hit_react","knockback","get_up"}
FIGHT={"jab","cross","hook","uppercut","punch","kick","roundhouse","sweep","jump_attack","slash","sword_slash","thrust","sword_thrust","guard","block","dodge","parry","hit_react","knockback","fall"}
FIGHT={"jab","cross","hook","uppercut","punch","kick","roundhouse","sweep","jump_attack","slash","sword_slash","thrust","sword_thrust","guard","block","dodge","parry","hit_react","knockback","fall"}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--motion',required=True);a=ap.parse_args()
    project=json.loads(Path(a.project).read_text(encoding='utf-8'));motion=json.loads(Path(a.motion).read_text(encoding='utf-8'))
    chars={c.get('characterId') for c in project.get('characters',[])};errors=[];warnings=[];shots=0;actors=0;beats=0
    duration=float(project.get('production',{}).get('targetDurationSeconds',0))
    for scene in motion.get('scenes',[]):
        for shot in scene.get('shots',[]):
            shots+=1;start=float(shot.get('startSeconds',0));end=start+float(shot.get('durationSeconds',0))
            if float(shot.get('durationSeconds',0))<=0:errors.append(f"{shot.get('shotId')}: durationSeconds must be positive")
            keys=(shot.get('camera') or {}).get('keyframes',[])
            kt=[float(k.get('time',0)) for k in keys]
            if len(kt)>1 and kt!=sorted(kt):errors.append(f"{shot.get('shotId')}: camera keyframes are not time-sorted")
            for actor in shot.get('actors',[]):
                actors+=1;cid=actor.get('characterId')
                if cid not in chars:errors.append(f"{shot.get('shotId')}: unknown characterId {cid}")
                action=str(actor.get('action','idle')).lower()
                if action not in ACTIONS:warnings.append(f"{shot.get('shotId')}: unregistered action '{action}' will use generic/VRMA fallback")
                for phase in actor.get('actionPhases',[]):
                    ps=float(phase.get('start',start));pe=float(phase.get('end',end))
                    if pe<=ps:errors.append(f"{shot.get('shotId')}: phase {phase.get('phase')} has end <= start")
                    if ps<start-.05 or pe>end+.05:warnings.append(f"{shot.get('shotId')}: phase {phase.get('phase')} lies outside shot bounds")
                for key_name in ('facialPerformance','rootKeyframes','jointKeyframes'):
                    key_list=actor.get(key_name,[])
                    if isinstance(key_list,list) and key_list:
                        kt=[float(k.get('time',start)) for k in key_list]
                        if kt!=sorted(kt):errors.append(f"{shot.get('shotId')}: {key_name} are not time-sorted")
                        if any(t<start-.05 or t>end+.05 for t in kt):warnings.append(f"{shot.get('shotId')}: {key_name} contain keys outside shot bounds")
                for beat in actor.get('combatBeats',[]):
                    beats+=1;bs=float(beat.get('startSeconds',beat.get('time',start)));bd=float(beat.get('durationSeconds',.6));impact=float(beat.get('impactSeconds',bs+bd*.58))
                    move=str(beat.get('move',beat.get('action',''))).lower()
                    if move not in FIGHT:errors.append(f"{shot.get('shotId')}: unsupported combat move '{move}'")
                    target=beat.get('target')
                    if target and target not in chars:errors.append(f"{shot.get('shotId')}: combat beat {move} targets unknown characterId {target}")
                    if target and target not in {x.get('characterId') for x in shot.get('actors',[])}:warnings.append(f"{shot.get('shotId')}: target {target} is not staged in this shot")
                    if bd<=0:errors.append(f"{shot.get('shotId')}: combat beat {move} has non-positive duration")
                    if impact<bs or impact>bs+bd:errors.append(f"{shot.get('shotId')}: impact for {move} must be inside its beat")
                    if bs<start-.05 or bs+bd>end+.05:warnings.append(f"{shot.get('shotId')}: combat beat {move} falls partly outside shot")
            # Warn if attacks name a target but no corresponding defensive/reaction beat is authored.
            actors_in_shot={x.get('characterId'):x for x in shot.get('actors',[])}
            offensive={'jab','cross','hook','uppercut','punch','kick','roundhouse','sweep','jump_attack','slash','sword_slash','thrust','sword_thrust'}
            for src_actor in shot.get('actors',[]):
                for beat in src_actor.get('combatBeats',[]):
                    if str(beat.get('move',beat.get('action',''))).lower() not in offensive: continue
                    target=beat.get('target')
                    if not target or target not in actors_in_shot: continue
                    impact=float(beat.get('impactSeconds',float(beat.get('startSeconds',beat.get('time',start)))+float(beat.get('durationSeconds',.6))*.58))
                    target_beats=actors_in_shot[target].get('combatBeats',[])
                    reactions=[b for b in target_beats if str(b.get('move',b.get('action',''))).lower() in {'block','parry','dodge','hit_react','knockback','fall'}]
                    matched=any(abs(float(b.get('startSeconds',b.get('time',start)))-impact)<=.55 or abs(float(b.get('impactSeconds',-1000))-impact)<=.55 for b in reactions)
                    if not matched:warnings.append(f"{shot.get('shotId')}: attack {beat.get('move')} hits {target} at {impact:.2f}s but no timed defensive/reaction beat is nearby")
            if end>duration+.08:warnings.append(f"{shot.get('shotId')}: shot extends beyond project duration")
    if not motion.get('scenes'):errors.append('motion plan has no scenes')
    report={'status':'passed' if not errors else 'failed','shots':shots,'actors':actors,'combatBeats':beats,'errors':errors,'warnings':warnings}
    report_path=Path(a.motion).parent/'motion_validation.json';report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2,ensure_ascii=False))
    raise SystemExit(0 if not errors else 2)
if __name__=='__main__':main()
