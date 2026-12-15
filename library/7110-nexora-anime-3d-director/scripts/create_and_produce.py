#!/usr/bin/env python3
"""Create a NEXORA project and run the complete audio/3D/QA pipeline in one command."""
import argparse, json, re, subprocess, sys, os, platform
from pathlib import Path

def read_caption_file(path: Path, characters: list[dict]) -> tuple[str, list[dict]]:
    """Read TXT or SRT/VTT; timed captions become single/multi-speaker line maps when labels match character names."""
    raw=path.read_text(encoding='utf-8-sig')
    if path.suffix.lower() not in {'.srt','.vtt'}:
        return raw.strip(), []
    blocks=re.split(r'\n\s*\n',raw.strip())
    lines=[]
    name_map={str(c.get('name','')).strip().lower():str(c.get('characterId')) for c in characters}
    name_map.update({str(c.get('characterId','')).strip().lower():str(c.get('characterId')) for c in characters})
    for block in blocks:
        rows=[x.strip() for x in block.splitlines() if x.strip()]
        timing=next((x for x in rows if '-->' in x),None)
        if not timing: continue
        m=re.search(r'(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})',timing)
        if not m: continue
        def sec(v):
            hh,mm,tail=v.replace(',', '.').split(':'); return int(hh)*3600+int(mm)*60+float(tail)
        text=' '.join(x for x in rows if x != timing and not re.fullmatch(r'\d+',x))
        if not text: continue
        cid=None
        speaker=re.match(r'^([^:]{1,40}):\s*(.*)$',text)
        if speaker:
            key=speaker.group(1).strip().lower()
            if key in name_map: cid=name_map[key]; text=speaker.group(2).strip()
        if cid is None and len(characters)==1: cid=str(characters[0].get('characterId'))
        if not cid:
            raise SystemExit(f"Caption line has no recognized speaker label and multiple characters exist: {text[:80]}. Add speaker names matching the project's character names or pass --speaker-map JSON.")
        lines.append({'characterId':cid,'text':text,'language':'id-ID','startSeconds':sec(m.group(1)),'endSeconds':sec(m.group(2))})
    return '\n'.join(x['text'] for x in lines), lines

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prompt',required=True)
    ap.add_argument('--duration',type=float)
    ap.add_argument('--output-dir',default='projects')
    ap.add_argument('--aspect-ratio',choices=['9:16','16:9','1:1'],default='9:16')
    ap.add_argument('--fps',type=int,default=30)
    ap.add_argument('--mode',choices=['auto','zero-asset','hybrid','full-asset'],default='auto')
    ap.add_argument('--language',choices=['auto','id-ID','en-US','ja-JP','ko-KR','ar-JO','es-ES','fr-FR'],default='auto',help='Dialogue language; auto detects explicit language in the prompt, otherwise Indonesian.')
    ap.add_argument('--no-auto-setup',action='store_true',help='Fail instead of running the local runtime setup when dependencies are missing.')
    ap.add_argument('--voiceover',help='Path to clean recorded dialogue; picture timing follows it without time-stretching.')
    ap.add_argument('--music-file',help='Path to user-supplied background music.')
    ap.add_argument('--transcript', help='Text transcript, SRT or VTT for uploaded voiceover; enables phrase-aware lip-sync.')
    ap.add_argument('--viseme-map', help='Provider-timestamped phoneme/viseme JSON for highest timing precision.')
    ap.add_argument('--speaker-map', help='JSON array of voiceoverLines with characterId/startSeconds/endSeconds/text.')
    ap.add_argument('--character-model', action='append', default=[], metavar='CHARACTER_ID=PATH', help='Attach a VRM/rigged GLB model to a character; repeatable.')
    ap.add_argument('--motion-asset', action='append', default=[], metavar='CHARACTER_ID:ACTION=PATH', help='Attach a VRMA animation clip to a character/action; repeatable.')
    ap.add_argument('--reference-video', help='One reference video for MediaPipe body-motion extraction. Map detected pose order with repeatable --mocap-character options.')
    ap.add_argument('--mocap-character', action='append', default=[], help='Character ID to retarget from reference-video pose order; repeatable.')
    ap.add_argument('--mocap-model', default='models/mocap/pose_landmarker_full.task', help='MediaPipe Pose Landmarker model path.')
    ap.add_argument('--mocap-sample-fps', type=float, default=30.0)
    ap.add_argument('--no-auto-mocap-install', action='store_true', help='Do not automatically install MediaPipe/model if reference-video is supplied.')
    ap.add_argument('--quality',choices=['preview','standard','high'],default='preview')
    ap.add_argument('--voice-engine',choices=['auto','remote','piper','espeak','none'])
    args=ap.parse_args()
    root=Path(__file__).resolve().parents[1]
    original_python=sys.executable
    venv_python=root/'.venv'/'bin'/'python'
    if os.name=='nt': venv_python=root/'.venv'/'Scripts'/'python.exe'
    py=str(venv_python) if venv_python.exists() else original_python
    output_dir=Path(args.output_dir)
    if not output_dir.is_absolute(): output_dir=(root/output_dir).resolve()
    def inspect_runtime(python_executable: str):
        result=subprocess.run([python_executable,str(root/'scripts/doctor.py')],capture_output=True,text=True)
        try: report=json.loads(result.stdout)
        except Exception: report={}
        caps=report.get('capabilities',{})
        ready=bool(caps.get('audioMixing',False) and caps.get('threeJs3DFrameRendering',False))
        speech=bool(caps.get('audioDialoguePathAvailable',False))
        return result, report, ready, speech

    doctor, doctor_report, runtime_ready, speech_ready = inspect_runtime(py)
    needs_dialogue_engine = not bool(args.voiceover)
    if not runtime_ready or (needs_dialogue_engine and not speech_ready):
        if args.no_auto_setup:
            print(doctor.stdout)
            raise SystemExit('Runtime belum siap dan --no-auto-setup aktif. Tidak ada render dimulai.')
        setup=root/'scripts'/('setup_runtime.bat' if os.name=='nt' else 'setup_runtime.sh')
        if not setup.exists(): raise SystemExit('Setup runtime tidak ditemukan; instalasi dihentikan.')
        print('[NEXORA] Runtime belum siap. Menjalankan setup otomatis: Python, Piper voice models, Node, Three.js, Chromium dan FFmpeg ...',flush=True)
        command=['cmd','/c',str(setup)] if os.name=='nt' else ['bash',str(setup)]
        setup_env=os.environ.copy()
        if args.voiceover: setup_env["NEXORA_SKIP_VOICE_DOWNLOAD"]="1"
        setup_result=subprocess.run(command,cwd=root,env=setup_env)
        if setup_result.returncode:
            raise SystemExit('Setup otomatis gagal. Periksa Node.js, Python, FFmpeg, izin instalasi, dan akses jaringan. Tidak ada MP4 yang diklaim selesai.')
        py=str(venv_python) if venv_python.exists() else original_python
        doctor, doctor_report, runtime_ready, speech_ready = inspect_runtime(py)
        if not runtime_ready:
            print(doctor.stdout)
            raise SystemExit('Three.js/Playwright/FFmpeg runtime masih belum siap setelah setup otomatis.')
        if needs_dialogue_engine and not speech_ready:
            print(doctor.stdout)
            raise SystemExit('Tidak ada mesin dialog tersedia setelah setup. Unggah voiceover atau pasang Piper/eSpeak/TTS Connector terlebih dahulu.')
    create=[py,str(root/'scripts/create_project.py'),'--prompt',args.prompt,'--output-dir',str(output_dir),
            '--aspect-ratio',args.aspect_ratio,'--fps',str(args.fps),'--mode',args.mode,'--language',args.language]
    if args.duration: create += ['--duration',str(args.duration)]
    p=subprocess.run(create,capture_output=True,text=True)
    if p.returncode:
        print(p.stderr or p.stdout,file=sys.stderr);raise SystemExit(p.returncode)
    project_path=Path(p.stdout.strip().splitlines()[-1])
    # Apply optional uploaded transcript, speaker map and reusable 3D assets to project manifest.
    project=json.loads(project_path.read_text(encoding='utf-8'))
    if args.transcript:
        transcript_text, caption_lines = read_caption_file(Path(args.transcript), project.get('characters',[]))
        project.setdefault('audio', {})['voiceoverScript']=transcript_text
        if caption_lines and not project.get('audio',{}).get('voiceoverLines'):
            project['audio']['voiceoverLines']=caption_lines
    if args.viseme_map:
        project.setdefault('audio', {})['visemeMapPath']=str(Path(args.viseme_map).resolve())
    if args.speaker_map:
        speaker_data=json.loads(Path(args.speaker_map).read_text(encoding='utf-8'))
        project.setdefault('audio', {})['voiceoverLines']=speaker_data if isinstance(speaker_data,list) else speaker_data.get('voiceoverLines', [])
    for spec in args.character_model:
        if '=' not in spec: raise SystemExit(f'Invalid --character-model: {spec}')
        cid, asset=spec.split('=',1)
        character=next((c for c in project['characters'] if c['characterId']==cid),None)
        if not character: raise SystemExit(f'Unknown characterId in --character-model: {cid}')
        character['modelPath']=str(Path(asset).resolve())
    for spec in args.motion_asset:
        if '=' not in spec or ':' not in spec.split('=',1)[0]: raise SystemExit(f'Invalid --motion-asset: {spec}')
        left, asset=spec.split('=',1); cid, action=left.split(':',1)
        character=next((c for c in project['characters'] if c['characterId']==cid),None)
        if not character: raise SystemExit(f'Unknown characterId in --motion-asset: {cid}')
        character.setdefault('motionAssets', {})[action]=str(Path(asset).resolve())
    project_path.write_text(json.dumps(project,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'[NEXORA] Project created: {project_path}',flush=True)

    # If the user supplied a reference video, extract and retarget body landmarks automatically.
    if args.reference_video:
        mocap_model=Path(args.mocap_model)
        if not mocap_model.is_absolute(): mocap_model=(root/mocap_model).resolve()
        try:
            import importlib.util
            mocap_ready=importlib.util.find_spec('mediapipe') is not None and importlib.util.find_spec('cv2') is not None and mocap_model.exists()
        except Exception:
            mocap_ready=False
        if not mocap_ready and not args.no_auto_mocap_install:
            setup_cmd=['bash',str(root/'scripts/install_optional_tools.sh'),'mocap'] if os.name!='nt' else ['cmd','/c',str(root/'scripts/setup_runtime.bat')]
            if os.name=='nt':
                raise SystemExit('Automatic MediaPipe mocap install is currently supported by the Linux/macOS optional-tool installer. Install requirements-mocap.txt and download the Pose Landmarker .task model on Windows, then rerun.')
            print('[NEXORA] Reference video supplied. Installing MediaPipe and downloading the official Pose Landmarker model...',flush=True)
            install_env=os.environ.copy();install_env['PYTHON']=py
            setup_result=subprocess.run(setup_cmd,cwd=root,env=install_env)
            if setup_result.returncode: raise SystemExit('MediaPipe setup failed; no mocap result was fabricated.')
            mocap_model=Path(args.mocap_model)
            if not mocap_model.is_absolute(): mocap_model=(root/mocap_model).resolve()
            mocap_ready=importlib.util.find_spec('mediapipe') is not None and importlib.util.find_spec('cv2') is not None and mocap_model.exists()
        if not mocap_ready: raise SystemExit('Reference video was supplied but MediaPipe/model is unavailable. No mocap result was fabricated.')
        targets=args.mocap_character or [str(project.get('characters',[{}])[0].get('characterId','char-protagonist'))]
        video=Path(args.reference_video).resolve()
        if not video.is_file(): raise SystemExit(f'Reference video not found: {video}')
        mocap_dir=project_path.parent/'mocap';mocap_dir.mkdir(parents=True,exist_ok=True)
        mocap_json=mocap_dir/'reference-pose.json'
        extract=[py,str(root/'scripts/mocap_extract.py'),'--video',str(video),'--model',str(mocap_model),'--output',str(mocap_json),'--max-poses',str(max(1,len(targets))),'--sample-fps',str(args.mocap_sample_fps)]
        result=subprocess.run(extract,cwd=root)
        if result.returncode: raise SystemExit('MediaPipe pose extraction failed; no motion retarget was written.')
        for pose_index, character_id in enumerate(targets):
            retarget=[py,str(root/'scripts/mocap_retarget.py'),'--input',str(mocap_json),'--project',str(project_path),'--character-id',character_id,'--pose-index',str(pose_index)]
            result=subprocess.run(retarget,cwd=root)
            if result.returncode: raise SystemExit(f'Motion retarget failed for {character_id}; review the detected pose count in {mocap_json}.')

    produce=[py,str(root/'scripts/produce.py'),'--project',str(project_path),'--quality',args.quality]
    if args.voiceover: produce += ['--voiceover',str(Path(args.voiceover).resolve())]
    if args.music_file: produce += ['--music-file',str(Path(args.music_file).resolve())]
    if args.viseme_map: produce += ['--viseme-map',str(Path(args.viseme_map).resolve())]
    if args.voice_engine: produce += ['--voice-engine',args.voice_engine]
    result=subprocess.run(produce)
    raise SystemExit(result.returncode)

if __name__=='__main__':main()
