#!/usr/bin/env python3
"""Verify that NEXORA output contains visible video, non-silent audio and required dialogue."""
import argparse, json, os, shutil, subprocess, wave
from pathlib import Path
import numpy as np

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--project',required=True); ap.add_argument('--video',required=True); ap.add_argument('--report',required=True); a=ap.parse_args()
    project_path=Path(a.project); root=project_path.parent; project=json.loads(project_path.read_text(encoding='utf-8'))
    video=Path(a.video); issues=[]; warnings=[]
    if not video.exists() or video.stat().st_size<12000: issues.append('MP4 missing or unexpectedly small')
    p=subprocess.run([os.getenv('FFPROBE_BIN') or shutil.which('ffprobe') or 'ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels','-show_entries','format=duration,size','-of','json',str(video)],capture_output=True,text=True)
    if p.returncode: issues.append('ffprobe could not read the video') ; probe={}
    else: probe=json.loads(p.stdout)
    streams=probe.get('streams',[])
    video_stream=next((s for s in streams if s.get('codec_type')=='video'),None)
    audio_stream=next((s for s in streams if s.get('codec_type')=='audio'),None)
    if not video_stream: issues.append('MP4 has no video stream')
    if not audio_stream: issues.append('MP4 has no audio stream')
    audio_dir=root/'audio'
    try:
        report=json.loads((audio_dir/'audio_report.json').read_text(encoding='utf-8'))
        source=json.loads((audio_dir/'audio_source.json').read_text(encoding='utf-8'))
        with wave.open(str(audio_dir/'voice_track.wav'),'rb') as w:
            raw=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
        voice_rms=float(np.sqrt(np.mean(raw*raw))) if raw.size else 0
        with wave.open(str(audio_dir/'audio_master.wav'),'rb') as w:
            rawm=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
        master_rms=float(np.sqrt(np.mean(rawm*rawm))) if rawm.size else 0
    except Exception as exc:
        report={}; source={}; voice_rms=0; master_rms=0; issues.append(f'Audio validation failed: {exc}')
    dialogue=[d for sc in project.get('scenes',[]) for d in sc.get('dialogue',[]) if str(d.get('text','')).strip()]
    voice_required=bool(project.get('audio',{}).get('voiceRequired',bool(dialogue)))
    voice_mode=source.get('voiceMode',report.get('voiceMode','unknown'))
    voice_count=int(source.get('voiceLinesRendered',report.get('voiceLinesRendered',0)))
    if voice_required and voice_mode!='uploaded-voiceover' and voice_count<len(dialogue):
        issues.append(f'Dialogue coverage incomplete: rendered {voice_count} / {len(dialogue)} expected lines')
    if voice_required and voice_rms<0.002: issues.append('Voice track is silent or too quiet')
    if master_rms<0.002: issues.append('Master audio is silent or too quiet')
    mix_report_path=audio_dir/'mix_report.json'
    mix_report=json.loads(mix_report_path.read_text(encoding='utf-8')) if mix_report_path.exists() else {}
    if voice_required and mix_report and not mix_report.get('voiceReferenceAvailable', False): issues.append('Mix report has no valid voice reference; dialogue may be missing')
    if voice_required and mix_report and abs(float(mix_report.get('musicVsVoiceDb', 0.0)) - (-6.0)) > 2.0: warnings.append('Music-to-voice ratio differs from the nominal -6 dB mix target')
    if voice_mode=='espeak-guide': warnings.append('Voice is eSpeak guide speech, not natural production voice')
    if voice_mode=='uploaded-voiceover' and not project.get('audio',{}).get('voiceoverScript') and not project.get('audio',{}).get('voiceoverLines'):
        warnings.append('Uploaded voiceover has no transcript/speaker map: mouth movement depends on audio-derived Rhubarb cues or jaw-envelope fallback.')
    schedule_path=audio_dir/'voice_schedule.json'
    schedule=json.loads(schedule_path.read_text(encoding='utf-8')) if schedule_path.exists() else {'lines':[]}
    requested_map=project.get('audio',{}).get('voiceoverLines',[])
    if requested_map:
        mapped_ids={str(x.get('characterId')) for x in schedule.get('lines',[]) if x.get('characterId')}
        expected_ids={str(x.get('characterId')) for x in requested_map if x.get('characterId')}
        if not expected_ids.issubset(mapped_ids): issues.append('Uploaded dialogue speaker map was not fully preserved in voice_schedule.json')
    viseme_path=root/'animation'/'visemes.json'
    viseme_report=json.loads(viseme_path.read_text(encoding='utf-8')) if viseme_path.exists() else {}
    if voice_required and viseme_report.get('source')=='audio-envelope-only': warnings.append('Lip-sync is jaw-amplitude-only; install Rhubarb or provide transcript/phoneme timings for stronger mouth-shape alignment.')
    if video_stream and audio_stream:
        duration=float(probe.get('format',{}).get('duration',0) or 0)
        target=float(project.get('production',{}).get('targetDurationSeconds',0) or 0)
        if target and abs(duration-target)>max(.5,target*.02): warnings.append(f'Video duration {duration:.2f}s differs from target {target:.2f}s')
    result={'status':'passed' if not issues else 'failed','video':str(video.resolve()),'videoBytes':video.stat().st_size if video.exists() else 0,
            'videoStream':video_stream,'audioStream':audio_stream,'videoDurationSeconds':float(probe.get('format',{}).get('duration',0) or 0),
            'voiceMode':voice_mode,'voiceLinesRendered':voice_count,'expectedDialogueLines':len(dialogue),'voiceRms':round(voice_rms,6),'mixReport':mix_report,
            'masterRms':round(master_rms,6),'visemeSource':viseme_report.get('source'),'visemeConfidence':viseme_report.get('confidence'),'speakerMapLines':len(schedule.get('lines',[])),'issues':issues,'warnings':warnings}
    out=Path(a.report);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2,ensure_ascii=False))
    raise SystemExit(0 if not issues else 2)
if __name__=='__main__':main()
