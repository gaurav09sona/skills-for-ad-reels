#!/usr/bin/env python3
"""Run an offline regression test for project, combat, audio, viseme and motion planning."""
from __future__ import annotations
import argparse, json, subprocess, sys, tempfile, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(cmd: list[str], label: str) -> str:
    print(f"[SELF-TEST] {label}", flush=True)
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"{label} failed:\n{p.stdout}\n{p.stderr}")
    return p.stdout

def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--duration',type=int,default=18)
    ap.add_argument('--language',default='id-ID')
    ap.add_argument('--keep',action='store_true',help='Keep generated test project under ./self-test-output')
    args=ap.parse_args()
    if not 8 <= args.duration <= 120: raise SystemExit('--duration must be between 8 and 120 seconds')
    temp = ROOT/'self-test-output' if args.keep else Path(tempfile.mkdtemp(prefix='nexora-selftest-'))
    prompt=f'Buat anime 3D dua pendekar bertarung dengan pedang di hutan berkabut, dialog {args.language}, musik orkestra dan efek suara, durasi {args.duration} detik.'
    out=run([sys.executable,str(ROOT/'scripts/create_project.py'),'--prompt',prompt,'--output-dir',str(temp),'--fps','30','--language',args.language], 'Zero-Asset project generator')
    project=Path(out.strip().splitlines()[-1]).resolve()
    project_dir=project.parent
    motion=project_dir/'animation'/'motion_plan.json'
    validation=json.loads(run([sys.executable,str(ROOT/'scripts/validate_motion_plan.py'),'--project',str(project),'--motion',str(motion)],'Combat motion validation'))
    if validation['errors'] or validation['warnings']:
        raise RuntimeError(f"Motion plan has errors/warnings: {validation}")
    run([sys.executable,str(ROOT/'scripts/audio_director.py'),'--project',str(project),'--voice-engine','espeak'],'Dialogue, music and SFX production')
    audio_dir=project_dir/'audio'
    for name in ('voice_track.wav','music_track.wav','sfx_track.wav','audio_master.wav'):
        f=audio_dir/name
        if not f.exists() or f.stat().st_size < 1024: raise RuntimeError(f'Missing or empty audio stem: {f}')
    audio_report=json.loads((audio_dir/'audio_report.json').read_text(encoding='utf-8'))
    if audio_report.get('voiceLinesRendered',0) <= 0: raise RuntimeError('No dialogue line was rendered.')
    mix=json.loads((audio_dir/'mix_report.json').read_text(encoding='utf-8'))
    music_db=float(mix.get('musicVsVoiceDb',999))
    if not -7.0 <= music_db <= -5.0: raise RuntimeError(f'Music ratio is outside expected −6 dB target: {music_db:.2f} dB')
    schedule=audio_dir/'voice_schedule.json'
    visemes=project_dir/'animation'/'visemes.json'
    run([sys.executable,str(ROOT/'scripts/generate_visemes.py'),'--schedule',str(schedule),'--output',str(visemes),'--fps','30'],'Dialogue-to-viseme mapping')
    viseme_data=json.loads(visemes.read_text(encoding='utf-8'))
    events=viseme_data.get('events',[])
    allowed={'AA','EE','EH','OH','OO','MBP','FV','DENTAL','REST'}
    if not events or any(e.get('viseme') not in allowed for e in events): raise RuntimeError('Viseme labels missing or incompatible with renderer.')
    controls=project_dir/'animation'/'audio_motion.json'
    run([sys.executable,str(ROOT/'scripts/analyze_audio_motion.py'),'--voice',str(audio_dir/'voice_track.wav'),'--music',str(audio_dir/'music_track.wav'),'--output',str(controls),'--fps','30','--visemes',str(visemes),'--schedule',str(schedule)],'Per-frame speaker and audio motion controls')
    control_data=json.loads(controls.read_text(encoding='utf-8'))
    frames=control_data.get('frames',[])
    active=sum(bool(f.get('activeSpeakers')) for f in frames)
    if not frames or active <= 0: raise RuntimeError('No active speaker frames were generated.')
    if len(frames) != round(args.duration*30): raise RuntimeError('Audio motion frame count does not match requested duration.')
    report={"status":"passed","language":args.language,"durationSeconds":args.duration,"shots":validation['shots'],"combatBeats":validation['combatBeats'],"dialogueLines":audio_report['voiceLinesRendered'],"voiceMode":audio_report.get('voiceMode'),"musicVsVoiceDb":round(music_db,2),"visemeEvents":len(events),"frameControls":len(frames),"activeSpeakerFrames":active,"projectPath":str(project) if args.keep else "temporary project (deleted on exit)","renderer3D":"not executed by this offline regression test; use doctor.py and full production pipeline"}
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 0

if __name__=='__main__':
    try: raise SystemExit(main())
    except Exception as exc:
        print(f'[SELF-TEST FAILED] {exc}',file=sys.stderr)
        raise SystemExit(1)
