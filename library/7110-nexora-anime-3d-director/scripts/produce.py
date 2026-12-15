#!/usr/bin/env python3
"""Execute the NEXORA audio -> viseme -> motion -> Three.js render -> QA pipeline."""
from __future__ import annotations
import argparse, json, os, subprocess, sys, tempfile, wave
from pathlib import Path


def run(cmd: list[str], label: str) -> None:
    print(f"\n[NEXORA] {label}", flush=True)
    p = subprocess.run(cmd, text=True, capture_output=False)
    if p.returncode:
        raise SystemExit(f"{label} failed (exit {p.returncode}). No success report was written.")


def wav_stats(path: Path) -> dict:
    import numpy as np
    with wave.open(str(path), "rb") as w:
        channels, width, rate, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        if width != 2:
            raise RuntimeError(f"Expected 16-bit PCM WAV: {path}")
        x = np.frombuffer(w.readframes(frames), dtype=np.int16).astype(np.float32) / 32768.0
    rms = float(np.sqrt(np.mean(x * x))) if x.size else 0.0
    peak = float(np.max(np.abs(x))) if x.size else 0.0
    return {"channels": channels, "sampleRate": rate, "frames": frames, "durationSeconds": round(frames / rate, 3),
            "rms": round(rms, 6), "peak": round(peak, 6), "bytes": path.stat().st_size}


def align_uploaded_voiceover(project: dict, project_dir: Path, audio_dir: Path, root: Path, fps: int) -> list[dict]:
    cfg = project.get("audio", {})
    # Whisper ASR provides words and timestamps, not speaker diarization.
    # Never assign a multi-speaker recording to the first character by guesswork.
    if cfg.get("whisperMultiSpeakerUnknown"):
        return []
    # Exact user/Claude speaker map takes priority over approximate phrase alignment.
    supplied_lines = cfg.get("voiceoverLines", [])
    if supplied_lines:
        voice_duration = wav_stats(audio_dir / "voice_track.wav")["durationSeconds"]
        validated = []
        known = {str(c.get("characterId")) for c in project.get("characters", [])}
        for i, line in enumerate(supplied_lines, 1):
            cid = str(line.get("characterId", cfg.get("voiceoverCharacterId", "")))
            start = float(line.get("startSeconds", 0))
            end = float(line.get("endSeconds", 0))
            text = str(line.get("text", "")).strip()
            if cid not in known:
                raise RuntimeError(f"voiceoverLines[{i}] references unknown characterId: {cid}")
            if start < 0 or end <= start or end > voice_duration + 0.05:
                raise RuntimeError(f"voiceoverLines[{i}] has invalid timing ({start:.3f}-{end:.3f}s) for {voice_duration:.3f}s voice file")
            if not text:
                raise RuntimeError(f"voiceoverLines[{i}] needs transcript text for phonetic lip-sync")
            validated.append({"dialogueId": str(line.get("dialogueId", f"uploaded-line-{i:03d}")),
                              "characterId": cid, "text": text,
                              "language": str(line.get("language", cfg.get("voiceoverLanguage", "id-ID"))),
                              "startSeconds": round(start, 4), "endSeconds": round(end, 4),
                              "emotion": str(line.get("emotion", "natural")), "provider": "user-supplied-speaker-map"})
        return validated

    transcript = str(cfg.get("voiceoverScript", "")).strip()
    if not transcript:
        return []
    script_file = audio_dir / "voiceover_transcript.txt"
    script_file.write_text(transcript + "\n", encoding="utf-8")
    alignment_dir = audio_dir / "alignment"
    voice_path = audio_dir / "voice_track.wav"
    run([sys.executable, str(root / "scripts" / "timing.py"), str(voice_path), str(script_file), "--out", str(alignment_dir)],
        "Align uploaded voiceover to transcript using speech/silence regions")
    data = json.loads((alignment_dir / "phrases.json").read_text(encoding="utf-8"))
    speaker = str(cfg.get("voiceoverCharacterId", project.get("characters", [{}])[0].get("characterId", "char-protagonist")))
    lines = []
    for index, phrase in enumerate(data.get("phrases", []), 1):
        lines.append({"dialogueId": f"voiceover-{index:03d}", "characterId": speaker, "text": phrase["text"],
                      "language": cfg.get("voiceoverLanguage", "id-ID"), "startSeconds": phrase["startSeconds"],
                      "endSeconds": phrase["endSeconds"], "provider": "uploaded-voiceover-transcript-alignment"})
    return lines



def media_duration(path: Path) -> float:
    ffprobe = os.getenv("FFPROBE_BIN") or "ffprobe"
    p = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffprobe cannot read uploaded dialogue: {p.stderr[-700:]}")
    try: return float(p.stdout.strip())
    except ValueError as exc: raise RuntimeError("Uploaded dialogue duration could not be determined.") from exc

def scale_time_fields(obj, factor: float):
    time_keys={"time","start","end","startSeconds","endSeconds","durationSeconds","impactSeconds","recoverySeconds","settleSeconds"}
    if isinstance(obj, dict):
        for key,value in list(obj.items()):
            if key in time_keys and isinstance(value,(int,float)) and not isinstance(value,bool): obj[key]=round(float(value)*factor,6)
            else: scale_time_fields(value,factor)
    elif isinstance(obj,list):
        for value in obj: scale_time_fields(value,factor)

def retime_to_uploaded_voice(project: dict, project_path: Path, voice_path: Path) -> dict:
    """Keep uploaded voice timing untouched; retime picture/shot plans to that duration."""
    actual=media_duration(voice_path)
    old=float(project.get("production",{}).get("targetDurationSeconds",actual))
    if actual<=0: raise RuntimeError("Uploaded dialogue has zero duration.")
    if abs(actual-old)>0.015:
        factor=actual/max(old,.001)
        audio_lines = json.loads(json.dumps(project.get("audio", {}).get("voiceoverLines", [])))
        scale_time_fields(project,factor)
        # Speaker timestamps belong to the original uploaded voice file; never scale these.
        if audio_lines:
            project.setdefault("audio", {})["voiceoverLines"] = audio_lines
        project.setdefault("production",{})["targetDurationSeconds"]=round(actual,4)
        project.setdefault("audio",{})["timingMaster"]="uploaded-dialogue"
        motion_path=project_path.parent/"animation"/"motion_plan.json"
        if motion_path.exists():
            motion=json.loads(motion_path.read_text(encoding="utf-8")); scale_time_fields(motion,factor)
            motion["timingMaster"]="uploaded-dialogue-audio"; motion["retimedByScale"] = factor
            motion_path.write_text(json.dumps(motion,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        print(f"[NEXORA] Picture timeline scaled {factor:.5f}x to match uploaded voice ({actual:.3f}s). Audio itself is not stretched.",flush=True)
    return project

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", required=True)
    ap.add_argument("--voiceover", help="Clean recorded voice/dialogue audio; used unchanged as timeline master.")
    ap.add_argument("--music-file", help="User-supplied background music; replaces the procedural score.")
    ap.add_argument("--viseme-map", help="Timestamped phoneme/viseme JSON from a TTS or forced aligner.")
    ap.add_argument("--quality", choices=["preview", "standard", "high"], default="preview")
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--fps", type=int)
    ap.add_argument("--voice-engine", choices=["auto", "piper", "remote", "espeak", "none"])
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--whisper-model", choices=["tiny","base","small","medium","large","turbo"], default="small", help="Optional local Whisper model for uploaded voiceover transcription.")
    ap.add_argument("--skip-whisper", action="store_true", help="Do not auto-transcribe uploaded voiceover.")
    ap.add_argument("--no-auto-whisper-install", action="store_true", help="Do not attempt to install Whisper when an uploaded voiceover has no transcript.")
    args = ap.parse_args()

    project_path = Path(args.project).resolve()
    if not project_path.exists(): raise SystemExit(f"Project not found: {project_path}")
    project_dir = project_path.parent
    root = Path(__file__).resolve().parents[1]
    project = json.loads(project_path.read_text(encoding="utf-8"))
    if args.voiceover:
        voice_path_arg=Path(args.voiceover).resolve()
        project=retime_to_uploaded_voice(project,project_path,voice_path_arg)
        project_path.write_text(json.dumps(project,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    prod = project.get("production", {})
    fps = int(args.fps or prod.get("fps", 24))
    if args.quality == "preview": fps = min(max(fps, 24), 60)
    aspect = str(prod.get("aspectRatio", "9:16"))
    if args.width and args.height: width, height = args.width, args.height
    elif args.quality == "preview":
        if aspect == "16:9": width, height = 1280, 720
        elif aspect == "1:1": width, height = 900, 900
        else: width, height = 720, 1280
    elif args.quality == "standard": width, height = int(prod.get("width", 1080)), int(prod.get("height", 1920))
    else:
        if aspect == "16:9": width, height = 2560, 1440
        elif aspect == "1:1": width, height = 1440, 1440
        else: width, height = 1440, 2560
    audio_dir = project_dir / "audio"
    animation_dir = project_dir / "animation"
    render_dir = project_dir / "renders"
    audio_dir.mkdir(parents=True, exist_ok=True); animation_dir.mkdir(parents=True, exist_ok=True); render_dir.mkdir(parents=True, exist_ok=True)

    # Stage 0: translate per-line emotional direction into provider-neutral controls.
    if any(str(line.get("text", "")).strip() for sc in project.get("scenes", []) for line in sc.get("dialogue", [])):
        run([sys.executable, str(root / "scripts" / "emotional_voice_direction.py"), "--project", str(project_path)],
            "Emotional Voice Direction: emotion, intonation, pacing, emphasis and pauses")
        project = json.loads(project_path.read_text(encoding="utf-8"))

    # Stage 1: create dialogue (recorded voiceover or configured, licensed TTS) and audio stems.
    audio_cmd = [sys.executable, str(root / "scripts" / "audio_director.py"), "--project", str(project_path)]
    if args.voiceover: audio_cmd += ["--voiceover", str(Path(args.voiceover).resolve())]
    if args.music_file: audio_cmd += ["--music-file", str(Path(args.music_file).resolve())]
    if args.voice_engine: audio_cmd += ["--voice-engine", args.voice_engine]
    run(audio_cmd, "Audio Director: dialogue, original music, ambience and SFX")

    audio_report_path = audio_dir / "audio_report.json"
    audio_report = json.loads(audio_report_path.read_text(encoding="utf-8"))
    voice_path, music_path, sfx_path, master_path = [audio_dir / n for n in ("voice_track.wav", "music_track.wav", "sfx_track.wav", "audio_master.wav")]
    for f in (voice_path, music_path, sfx_path, master_path):
        if not f.exists() or f.stat().st_size < 1024: raise SystemExit(f"Required audio stem missing or empty: {f}")
    voice_metrics = wav_stats(voice_path); master_metrics = wav_stats(master_path)
    dialogue_lines = [line for s in project.get("scenes", []) for line in s.get("dialogue", []) if str(line.get("text", "")).strip()]
    voice_required = bool(project.get("audio", {}).get("voiceRequired", bool(dialogue_lines)))
    voice_mode = str(audio_report.get("voiceMode", "unknown"))
    voice_count = int(audio_report.get("voiceLinesRendered", 0))
    if voice_required and voice_mode != "uploaded-voiceover" and voice_count <= 0:
        raise SystemExit("Dialogue is required, but no dialogue lines were synthesized. Render is blocked to prevent a music-only MP4.")
    if voice_required and voice_metrics["rms"] < 0.002:
        raise SystemExit("Voice track is effectively silent. Render is blocked.")
    if master_metrics["rms"] < 0.002:
        raise SystemExit("Master mix is effectively silent. Render is blocked.")

    # Optional Whisper ASR: transcribe user audio when no transcript/speaker map was provided.
    # Whisper does not diarize speakers; auto-map only when the project has a single character.
    if voice_mode == "uploaded-voiceover" and not args.skip_whisper:
        audio_cfg = project.setdefault("audio", {})
        has_text = bool(str(audio_cfg.get("voiceoverScript", "")).strip() or audio_cfg.get("voiceoverLines"))
        if not has_text:
            try:
                import importlib.util
                whisper_installed = importlib.util.find_spec("whisper") is not None
            except Exception:
                whisper_installed = False
            if not whisper_installed and not args.no_auto_whisper_install:
                requirements = root / "requirements-whisper.txt"
                print("[NEXORA] Uploaded dialogue has no transcript. Installing the optional local Whisper ASR dependency automatically; the selected model will download on first use.", flush=True)
                install = subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "-r", str(requirements)], text=True, capture_output=True)
                if install.returncode == 0:
                    try:
                        import importlib.util
                        whisper_installed = importlib.util.find_spec("whisper") is not None
                    except Exception:
                        whisper_installed = False
                else:
                    detail = (install.stderr or install.stdout or "pip install failed")[-1200:]
                    print(f"[NEXORA][NOTICE] Whisper auto-install unavailable: {detail}. Continuing without invented transcript.", flush=True)
            if whisper_installed:
                transcript_dir = audio_dir / "transcription"
                run([sys.executable, str(root / "scripts" / "transcribe_whisper.py"), "--audio", str(voice_path),
                     "--out-dir", str(transcript_dir), "--model", args.whisper_model, "--word-timestamps"],
                    "Whisper ASR: transcript, language and optional word timestamps")
                transcript_data = json.loads((transcript_dir / "transcript.json").read_text(encoding="utf-8"))
                audio_cfg["voiceoverScript"] = transcript_data.get("text", "")
                audio_cfg["voiceoverLanguage"] = str(transcript_data.get("language") or audio_cfg.get("voiceoverLanguage", "id-ID"))
                audio_cfg["whisperTranscriptPath"] = str((transcript_dir / "transcript.json").resolve())
                if len(project.get("characters", [])) == 1:
                    only_character = str(project["characters"][0].get("characterId"))
                    audio_cfg["voiceoverCharacterId"] = only_character
                else:
                    audio_cfg["whisperMultiSpeakerUnknown"] = True
                    print("[NEXORA][NOTICE] Whisper created a transcript, but it does not identify speakers. Multi-character lip-sync is held in neutral until a speaker-labelled SRT/VTT or voiceoverLines map is supplied; no speaker identity is fabricated.", flush=True)
                project_path.write_text(json.dumps(project, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            else:
                print("[NEXORA][NOTICE] Whisper is not installed. Uploaded audio will be preserved; lip-sync will use Rhubarb/audio fallback. Optional install: bash scripts/install_optional_tools.sh whisper", flush=True)

    schedule_path = audio_dir / "voice_schedule.json"
    schedule = json.loads(schedule_path.read_text(encoding="utf-8")) if schedule_path.exists() else {"lines": []}
    if voice_mode == "uploaded-voiceover":
        aligned = align_uploaded_voiceover(project, project_dir, audio_dir, root, fps)
        if aligned: schedule = {"voiceMode": voice_mode, "lines": aligned}
        elif voice_required:
            speaker = "__unknown_speaker__" if project.get("audio", {}).get("whisperMultiSpeakerUnknown") else str(project.get("audio", {}).get("voiceoverCharacterId", project.get("characters", [{}])[0].get("characterId", "char-protagonist")))
            voice_duration = wav_stats(voice_path)["durationSeconds"]
            schedule = {"voiceMode": voice_mode, "lines": [{"dialogueId": "uploaded-voiceover", "characterId": speaker,
                        "text": "", "language": project.get("audio", {}).get("voiceoverLanguage", "id-ID"),
                        "startSeconds": 0.0, "endSeconds": voice_duration, "provider": "uploaded-voiceover-amplitude-only"}]}
            if project.get("audio", {}).get("whisperMultiSpeakerUnknown"):
                print("[NEXORA][NOTICE] Whisper produced transcript but no speaker identity. Mouth assignment is intentionally withheld; supply speaker-labelled SRT/VTT or audio.voiceoverLines to avoid animating the wrong character.", flush=True)
            else:
                print("[NEXORA][NOTICE] Uploaded voiceover has no transcript; only the designated speaker's jaw follows the voice envelope. Add audio.voiceoverScript for word/viseme approximation.", flush=True)
    schedule_path.write_text(json.dumps(schedule, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Stage 2: audio-to-mouth cue analysis. Rhubarb is preferred when installed.
    viseme_path = animation_dir / "visemes.json"
    fallback_viseme_path = animation_dir / "visemes_text_fallback.json"
    if schedule.get("lines") and any(str(x.get("text","")).strip() for x in schedule.get("lines",[])):
        run([sys.executable, str(root / "scripts" / "generate_visemes.py"), "--schedule", str(schedule_path), "--output", str(fallback_viseme_path), "--fps", str(fps)],
            "Prepare transcript-derived fallback visemes")
    lipsync_cmd=[sys.executable,str(root/"scripts"/"lipsync_from_audio.py"),"--voice",str(voice_path),"--output",str(viseme_path),"--schedule",str(schedule_path),"--fps",str(fps),
                 "--default-speaker",("__unknown_speaker__" if project.get("audio",{}).get("whisperMultiSpeakerUnknown") else str(project.get("audio",{}).get("voiceoverCharacterId",project.get("characters",[{}])[0].get("characterId","char-protagonist")))) ,
                 "--language",str(project.get("audio",{}).get("voiceoverLanguage","id-ID"))]
    if fallback_viseme_path.exists(): lipsync_cmd += ["--fallback-visemes",str(fallback_viseme_path)]
    viseme_map = args.viseme_map or project.get("audio", {}).get("visemeMapPath")
    if viseme_map:
        viseme_file=Path(viseme_map)
        if not viseme_file.is_absolute(): viseme_file=(project_dir/viseme_file).resolve()
        lipsync_cmd += ["--viseme-map", str(viseme_file)]
    run(lipsync_cmd,"Audio-to-viseme alignment: Rhubarb phonetic cues or documented fallback")
    viseme_report=json.loads(viseme_path.read_text(encoding="utf-8"))
    print(f"[NEXORA] Lip-sync source: {viseme_report.get('source')} ({viseme_report.get('confidence')}); events={len(viseme_report.get('events',[]))}",flush=True)

    # Stage 3: run audio-envelope controls; voice and music are independent inputs.
    motion_control = project.get("motionControl", {})
    audio_motion_path = animation_dir / "audio_motion.json"
    run([sys.executable, str(root / "scripts" / "analyze_audio_motion.py"), "--voice", str(voice_path), "--music", str(music_path),
         "--output", str(audio_motion_path), "--fps", str(fps),
         "--voice-sensitivity", str(motion_control.get("voiceSensitivity", 1.7)),
         "--music-sensitivity", str(motion_control.get("musicSensitivity", 1.15)),
         "--motion-sensitivity", str(motion_control.get("motionSensitivity", 1.25)),
         "--noise-floor", str(motion_control.get("noiseFloor", 0.008)),
         "--attack-ms", str(motion_control.get("attackMs", 45)),
         "--release-ms", str(motion_control.get("releaseMs", 150)),
         "--visemes", str(viseme_path), "--schedule", str(schedule_path)], "Analyze voice/music dynamics for frame-synchronized animation controls")

    # Preserve authored choreography; create fallback only if no plan exists.
    motion_path = animation_dir / "motion_plan.json"
    if not motion_path.exists():
        raise SystemExit("animation/motion_plan.json is missing. Create a shot-level motion plan before rendering.")
    motion = json.loads(motion_path.read_text(encoding="utf-8"))
    if not motion.get("scenes"): raise SystemExit("motion_plan.json contains no scene/shot choreography.")

    # Stage 4: actual Three.js real-time 3D scene, camera and procedural articulated character rig.
    output = render_dir / f"{project.get('projectId','nexora')}-{args.quality}.mp4"
    render_cmd = ["node", str(root / "scripts" / "render_3d.mjs"), "--project", str(project_path), "--output", str(output),
                  "--width", str(width), "--height", str(height), "--fps", str(fps)]
    if args.resume: render_cmd.append("--resume")
    run(render_cmd, "Three.js renderer: 3D world, articulated rig, motion plan, camera and facial animation")
    if not output.exists() or output.stat().st_size < 12000: raise SystemExit("3D renderer did not create a valid MP4.")

    # Stage 5: independent QA for both video streams and actual dialogue track.
    qa_path = project_dir / "qa_report.json"
    run([sys.executable, str(root / "scripts" / "quality_check.py"), "--project", str(project_path), "--video", str(output), "--report", str(qa_path)],
        "Quality gate: video/audio streams, dialogue and mix-level verification")
    qa = json.loads(qa_path.read_text(encoding="utf-8"))
    if qa.get("status") != "passed": raise SystemExit("QA did not pass. Review qa_report.json; do not deliver this render as finished.")

    # Stage 6: additional frame-level black/freeze/silence checks; intentional holds remain review warnings.
    auto_qa_path = project_dir / "automatic_qa_report.json"
    run([sys.executable, str(root / "scripts" / "automatic_quality_control.py"), "--project", str(project_path),
         "--video", str(output), "--report", str(auto_qa_path)],
        "Automatic QC: black frames, frozen spans, silence intervals and separate stem levels")
    auto_qa = json.loads(auto_qa_path.read_text(encoding="utf-8"))
    if auto_qa.get("status") == "failed": raise SystemExit("Automatic QC found hard failures. Do not deliver as finished.")

    # Stage 7: create a non-destructive DaVinci Resolve handoff timeline with separate audio stems.
    fcpxml_path = project_dir / "postproduction" / f"{project.get('projectId','nexora')}.fcpxml"
    run([sys.executable, str(root / "scripts" / "davinci_fcpxml.py"), "--project", str(project_path),
         "--video", str(output), "--output", str(fcpxml_path)],
        "DaVinci Resolve handoff: FCPXML timeline with editable dialogue/music/SFX stems")

    transcript_asset = audio_dir / "transcription" / "transcript.json"
    mocap_reports = sorted(str(path.resolve()) for path in animation_dir.glob("mocap_report_*.json"))
    mocap_pose_asset = project_dir / "mocap" / "reference-pose.json"
    report = {"status": "rendered-and-qa-verified", "projectId": project.get("projectId"), "video": str(output),
              "transcript": str(transcript_asset.resolve()) if transcript_asset.exists() else None,
              "mocapPoseData": str(mocap_pose_asset.resolve()) if mocap_pose_asset.exists() else None,
              "mocapReports": mocap_reports,
              "voiceMode": voice_mode, "voiceLinesRendered": voice_count, "voiceMetrics": voice_metrics,
              "masterAudioMetrics": master_metrics, "voiceoverIsUnmodified": voice_mode == "uploaded-voiceover",
              "visemeSource": viseme_report.get("source"), "visemeConfidence": viseme_report.get("confidence"),
              "visemePhonemeAccurate": bool(viseme_report.get("phonemeAccurate", False)),
              "visemeTimestampedSource": bool(viseme_report.get("timestampedSource", False)),
              "speakerMappedVisemeEvents": int(viseme_report.get("speakerMappedEvents", 0)),
              "musicMode": audio_report.get("musicMode", "procedural-original-score"), "timingMaster": "uploaded-dialogue-audio" if voice_mode == "uploaded-voiceover" else "authored-project-timeline",
              "renderer": "Three.js + Playwright Chromium + FFmpeg", "renderKind": "real-time 3D scene with procedural articulated character rig",
              "qaReport": str(qa_path), "automaticQAReport": str(auto_qa_path), "davinciFCPXML": str(fcpxml_path), "assets": {"voice": str(voice_path), "music": str(music_path), "sfx": str(sfx_path),
              "master": str(master_path), "motionPlan": str(motion_path), "audioMotion": str(audio_motion_path), "visemes": str(viseme_path)}}
    (project_dir / "production_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n[NEXORA] PRODUCTION COMPLETE — MP4, DIALOGUE, MUSIC, SFX AND QA VERIFIED\n" + json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    try: main()
    except (RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(f"[NEXORA PRODUCTION ERROR] {exc}", file=sys.stderr)
        raise SystemExit(1)
