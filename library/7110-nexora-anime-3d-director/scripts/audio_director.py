#!/usr/bin/env python3
"""NEXORA Audio Director: human voice/TTS + procedural score/SFX + strict voice gate."""
from __future__ import annotations
import argparse, json, math, os, shutil, subprocess, tempfile, wave, sys
from pathlib import Path
import numpy as np

SR = 48000

def read_audio(path: Path, sample_rate: int = SR) -> np.ndarray:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is required to decode the supplied voice recording.")
    cmd = [ffmpeg, "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-acodec", "pcm_f32le",
           "-ar", str(sample_rate), "-ac", "2", "pipe:1"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode:
        raise RuntimeError(f"Could not decode audio {path}: {p.stderr.decode('utf-8','replace')[-500:]}")
    data = np.frombuffer(p.stdout, dtype=np.float32).copy()
    if data.size == 0 or data.size % 2:
        raise RuntimeError(f"Audio file is empty or malformed: {path}")
    return data.reshape(-1, 2)

def write_wav(path: Path, audio: np.ndarray, sample_rate: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.asarray(audio, dtype=np.float32)
    if data.ndim == 1:
        data = np.column_stack([data, data])
    data = np.clip(data, -1, 1)
    pcm = (data * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sample_rate)
        w.writeframes(pcm.tobytes())

def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.asarray(x, dtype=np.float64) ** 2))) if x.size else 0.0


def fit_music_track(track: np.ndarray, target_samples: int, crossfade_seconds: float = 0.22) -> np.ndarray:
    """Trim or seamless-loop BGM to picture duration. Never time-stretch the source."""
    if track.ndim != 2 or track.shape[1] != 2:
        raise ValueError("Background music must decode to stereo audio.")
    if target_samples <= 0:
        raise ValueError("Target music duration must be positive.")
    if len(track) >= target_samples:
        out = track[:target_samples].copy()
    else:
        cross = min(int(crossfade_seconds * SR), max(0, len(track) // 4))
        out = track.copy()
        while len(out) < target_samples:
            remaining = target_samples - len(out)
            if cross and len(out) >= cross and len(track) > cross:
                blend_n = min(cross, remaining)
                if blend_n:
                    alpha = np.linspace(0.0, 1.0, blend_n, endpoint=False, dtype=np.float32)[:, None]
                    blend = out[-blend_n:] * (1.0 - alpha) + track[:blend_n] * alpha
                    out = np.concatenate([out[:-blend_n], blend], axis=0)
                append = track[cross:]
            else:
                append = track
            if not len(append):
                append = track
            out = np.concatenate([out, append[:max(0, target_samples-len(out))]], axis=0)
        out = out[:target_samples]
    # 1.2s end fade avoids a hard cut without changing tempo.
    fade_n = min(int(1.2 * SR), len(out))
    if fade_n:
        out[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
    return out.astype(np.float32)

def make_score(duration: float, mood: str) -> np.ndarray:
    n = max(1, int(duration * SR)); t = np.arange(n, dtype=np.float32) / SR
    progressions = [
        (130.81,164.81,196.00,246.94),(110.00,130.81,164.81,220.00),
        (87.31,130.81,174.61,220.00),(98.00,146.83,196.00,246.94)
    ]
    score = np.zeros(n, dtype=np.float32)
    chord_len = max(5.0, duration / 4.0)
    for ci,chord in enumerate(progressions):
        start=int(ci*chord_len*SR); end=min(n,int((ci+1)*chord_len*SR))
        if start>=n: break
        lt=t[start:end]-ci*chord_len
        fade=np.clip(lt/1.5,0,1)*np.clip((duration/4-lt)/2,0,1)
        layer=np.zeros(end-start,dtype=np.float32)
        for j,f in enumerate(chord):
            layer += np.sin(2*np.pi*f*lt+j*.71).astype(np.float32)*(.18/(j+1)**.35)
            layer += np.sin(2*np.pi*(f*2.003)*lt+j).astype(np.float32)*.025
        score[start:end] += layer*fade
    notes=[261.63,329.63,392.00,493.88,392.00,329.63]
    beat=.72
    for k,st in enumerate(np.arange(.8,duration,beat)):
        i=int(st*SR); length=min(int(.95*SR),n-i)
        if length<=0: continue
        lt=np.arange(length,dtype=np.float32)/SR
        env=np.exp(-lt*3.0)*np.sin(np.pi*np.clip(lt/.95,0,1))
        score[i:i+length]+=np.sin(2*np.pi*notes[k%len(notes)]*lt)*env*.11
    score += .055*np.sin(2*np.pi*65.41*t)*(0.55+0.45*np.sin(2*np.pi*t/8)**2)
    if any(x in mood.lower() for x in ("dark","horror","tension","misteri")):
        score += .035*np.sin(2*np.pi*49*t)
    score *= np.clip(t/2.5,0,1)*np.clip((duration-t)/3.5,0,1)
    peak=float(np.max(np.abs(score))) or 1.0
    return (score/max(1.0,peak/.72)).astype(np.float32)

def make_sfx(duration: float, scenes: list[dict], motion_scenes: list[dict] | None = None) -> np.ndarray:
    n=max(1,int(duration*SR)); t=np.arange(n,dtype=np.float32)/SR
    out=np.zeros(n,dtype=np.float32); rng=np.random.default_rng(1303)
    # General environmental beds, kept intentionally below dialogue.
    if any(k in str(s.get("atmosphere","")).lower() for s in scenes for k in ("rain","hujan")):
        length=min(n,int(duration*SR))
        noise=rng.normal(0,1,length).astype(np.float32)
        smooth=np.convolve(noise,np.ones(90,dtype=np.float32)/90,mode="same")
        out[:length] += smooth*.11
    if any(k in str(s.get("atmosphere","")).lower() for s in scenes for k in ("forest","hutan","wind","angin")):
        out += np.sin(2*np.pi*38*t).astype(np.float32)*.006
    cursor=0.0
    events=[]
    for scene in scenes:
        for shot in scene.get("shots",[]):
            for cue in shot.get("audioCues",[]):
                events.append((float(cue.get("time",cursor)),str(cue.get("cue","transition"))))
            cursor += float(shot.get("durationSeconds",0))
        for cue in scene.get("audioCues",[]):
            events.append((float(cue.get("time",cursor)),str(cue.get("cue","transition"))))
    # Motion-plan cues carry absolute video timestamps and are the source of scene-specific SFX.
    for scene in (motion_scenes or []):
        for shot in scene.get("shots", []):
            for cue in shot.get("audioCues", []):
                events.append((float(cue.get("time", shot.get("startSeconds", 0))), str(cue.get("cue", "transition"))))
            for cue in shot.get("vfxEvents", []):
                label=str(cue.get("effect", "visual event"))
                if any(k in label.lower() for k in ("portal", "impact", "flash", "reveal", "burst", "gerbang", "cahaya")):
                    events.append((float(cue.get("time", shot.get("startSeconds", 0))), label))
    for start_s,label in events:
        i=max(0,int(start_s*SR))
        if i>=n: continue
        d=min(.9,(n-i)/SR); m=max(1,int(d*SR)); lt=np.arange(m,dtype=np.float32)/SR
        env=np.sin(np.pi*np.clip(lt/max(d,.001),0,1))**2
        low=label.lower()
        if any(k in low for k in ("whoosh","transisi","angin","masuk")):
            sig=rng.normal(0,1,m).astype(np.float32)*.12 + np.sin(2*np.pi*(90+900*lt/max(d,.1))*lt)*.12
        elif any(k in low for k in ("impact","impact","hantam","ledak","crash")):
            sig=rng.normal(0,1,m).astype(np.float32)*.23*np.exp(-lt*7) + np.sin(2*np.pi*65*lt)*.25*np.exp(-lt*8)
        elif any(k in low for k in ("portal","shimmer","cahaya","magis","ting")):
            sig=(np.sin(2*np.pi*880*lt)+.6*np.sin(2*np.pi*1320*lt))*np.exp(-lt*2)*.11
        elif any(k in low for k in ("foot","langkah","walk","tapak")):
            sig=np.sin(2*np.pi*(95+8*np.sin(2*np.pi*4*lt))*lt)*np.exp(-lt*12)*.18
        else:
            sig=rng.normal(0,1,m).astype(np.float32)*.08
        out[i:i+m] += sig*env
    return np.clip(out,-1,1)

def _decode_remote(blob: bytes, workdir: Path) -> np.ndarray:
    tmp=workdir/"tts-response.bin"; tmp.write_bytes(blob)
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg: raise RuntimeError("FFmpeg is needed to decode TTS audio.")
    p=subprocess.run([ffmpeg,"-y","-v","error","-i",str(tmp),"-f","f32le","-acodec","pcm_f32le","-ar",str(SR),"-ac","1","pipe:1"],capture_output=True)
    tmp.unlink(missing_ok=True)
    if p.returncode: raise RuntimeError("TTS endpoint returned an unsupported/invalid audio format.")
    mono=np.frombuffer(p.stdout,dtype=np.float32).copy()
    if not mono.size: raise RuntimeError("TTS provider returned an empty audio file.")
    return np.column_stack([mono,mono])

def remote_tts(text: str, character: dict, line: dict, workdir: Path) -> np.ndarray:
    import urllib.request
    endpoint=os.getenv("NEXORA_TTS_ENDPOINT","").strip()
    if not endpoint: raise RuntimeError("NEXORA_TTS_ENDPOINT is not configured.")
    model=os.getenv("NEXORA_TTS_MODEL","tts-1")
    cid=str(character.get("characterId","")).upper()
    key="NEXORA_TTS_VOICE_"+ "".join(c if c.isalnum() else "_" for c in cid)
    voice=os.getenv(key,"").strip() or str(character.get("voice",{}).get("ttsVoice","")).strip() or os.getenv("NEXORA_TTS_VOICE","").strip()
    if not voice: raise RuntimeError(f"No voice configured for {character.get('name','speaker')}. Set {key} or voice.ttsVoice.")
    request_data={"model":model,"input":text,"voice":voice,"response_format":"wav"}
    # Providers that support expressive speech instructions can use per-line direction.
    if os.getenv("NEXORA_TTS_INCLUDE_INSTRUCTIONS", "0").lower() in ("1", "true", "yes"):
        profile=character.get("voice", {})
        direction=line.get("voiceDirection", {})
        request_data["instructions"]=(
            f"Speak in {line.get('language','id-ID')}. Voice identity: {profile.get('description','original natural voice')}. "
            f"Delivery: {line.get('delivery','natural conversational')}. Emotion: {direction.get('emotion',line.get('emotion','neutral'))}. "
            f"Acting direction: {direction.get('actingDirection','natural clear speech')}. "
            f"Intensity: {direction.get('intensity',0.6)}. Rate tendency: {direction.get('rate',1.0)}. "
            f"Pitch tendency: {direction.get('pitchSemitones',0)} semitones. "
            f"Emphasis words: {', '.join(direction.get('emphasisWords', []))}. "
            f"Breath cue: {direction.get('breathCue','natural breathing')}. "
            "Use natural conversational pacing, clear diction, and appropriate pauses. Do not sing."
        )
    payload=json.dumps(request_data).encode()
    headers={"Content-Type":"application/json","Accept":"audio/*"}
    token=os.getenv("NEXORA_TTS_API_KEY","").strip()
    if token: headers["Authorization"]="Bearer "+token
    req=urllib.request.Request(endpoint,data=payload,headers=headers,method="POST")
    try:
        with urllib.request.urlopen(req,timeout=120) as r: blob=r.read()
    except Exception as exc:
        raise RuntimeError(f"TTS request failed for {character.get('name','speaker')}: {exc}") from exc
    return _decode_remote(blob,workdir)

def piper_model_for(character: dict) -> tuple[str, str]:
    """Resolve local bundled/downloaded voice models; .env is not required."""
    root = Path(__file__).resolve().parents[1]
    voice = character.get("voice", {})
    cid = str(character.get("characterId", "character")).upper()
    suffix = "".join(c if c.isalnum() else "_" for c in cid)
    configured = (
        os.getenv(f"PIPER_MODEL_{suffix}", "").strip()
        or os.getenv("PIPER_MODEL", "").strip()
        or str(voice.get("piperModel", "")).strip()
    )
    config = (
        os.getenv(f"PIPER_CONFIG_{suffix}", "").strip()
        or os.getenv("PIPER_CONFIG", "").strip()
        or str(voice.get("piperConfig", "")).strip()
    )
    candidates: list[Path] = []
    if configured:
        requested = Path(configured).expanduser()
        candidates.extend([requested] if requested.is_absolute() else [root / requested, root / "models" / "voices" / requested.name])
    # Language-aware defaults from the upstream Piper catalogue. The official upstream
    # catalogue currently has English voices but no Indonesian entry. An Indonesian
    # model is only used if the user explicitly installs/configures one in this folder.
    language = str(voice.get("language", voice.get("languages", ["id-ID"])[0] if voice.get("languages") else "id-ID"))
    if language.lower().startswith("id"):
        candidates.append(root / "models" / "voices" / "id_ID-news_tts-medium.onnx")
    elif language.lower().startswith("en"):
        gender = str(voice.get("genderPresentation", "male")).lower()
        default_name = "en_US-amy-medium.onnx" if gender == "female" else "en_US-joe-medium.onnx"
        candidates.append(root / "models" / "voices" / default_name)
    for candidate in candidates:
        candidate = candidate.expanduser().resolve()
        if candidate.is_file():
            model = str(candidate)
            if not config:
                sidecar = Path(model + ".json")
                if sidecar.is_file(): config = str(sidecar)
            return model, config
    return configured, config

def piper_tts(text: str, workdir: Path, character: dict, line: dict | None = None) -> np.ndarray:
    exe = shutil.which(os.getenv("PIPER_EXECUTABLE", "piper"))
    model, config = piper_model_for(character)
    if not model or not Path(model).is_file():
        raise RuntimeError(f"Piper neural voice model is unavailable for {character.get('name','speaker')}: {model or 'not installed'}")
    target = workdir / f"piper-{character.get('characterId','speaker')}.wav"
    cmd = ([exe, "--model", model, "--output_file", str(target)] if exe else
           [sys.executable, "-m", "piper", "-m", model, "-f", str(target)])
    if config and Path(config).is_file():
        cmd += ["--config", config]
    profile = character.get("voice", {})
    if exe:
        direction=(line or {}).get("voiceDirection", {})
        rate=float(direction.get("rate",1.0) or 1.0)
        base_length=float(profile.get("lengthScale",1.0))
        if profile.get("lengthScale") is not None or direction:
            # Piper length_scale below 1.0 is faster; above 1.0 is slower.
            cmd += ["--length_scale", str(max(.65,min(1.5,base_length/max(.65,min(1.5,rate)))))]
        if profile.get("noiseScale") is not None:
            cmd += ["--noise_scale", str(float(profile["noiseScale"]))]
        if profile.get("noiseW") is not None:
            cmd += ["--noise_w", str(float(profile["noiseW"]))]
    # Piper multi-speaker models may define a speaker ID per character.
    project_file = workdir.parent.parent / "project.json"
    try:
        project = json.loads(project_file.read_text(encoding="utf-8"))
        speaker_id = project.get("audio", {}).get("piperSpeakerIds", {}).get(character.get("characterId"))
        if speaker_id is not None:
            cmd += ["--speaker", str(int(speaker_id))]
    except Exception:
        pass
    if exe:
        proc = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True)
    else:
        cmd += ["--", text]
        proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode or not target.exists() or target.stat().st_size < 1024:
        raise RuntimeError("Piper TTS failed: " + proc.stderr.decode("utf-8", "replace")[-1000:])
    try:
        audio = read_audio(target)
    finally:
        target.unlink(missing_ok=True)
    return audio

def espeak_guide(text: str, language: str, character: dict, workdir: Path, line: dict | None = None) -> np.ndarray:
    """Offline guide-voice fallback: eSpeak-NG/eSpeak, macOS say, or Windows SAPI."""
    exe=shutil.which("espeak-ng") or shutil.which("espeak")
    lang="id" if language.startswith("id") else ("en-us" if language.startswith("en") else language.split("-")[0])
    profile=character.get("voice",{})
    direction=(line or {}).get("voiceDirection", {})
    speed=int(max(105,min(230,155*float(profile.get("pace",1.0))*float(direction.get("rate",1.0) or 1.0))))
    base_pitch={"low":34,"mid-low":42,"mid":50,"mid-high":61,"high":70}.get(profile.get("pitch","mid"),50)
    pitch=int(max(20,min(80,base_pitch+float(direction.get("pitchSemitones",0) or 0)*2.2)))
    target=workdir/f"system-guide-{character.get('characterId','speaker')}.wav"
    if exe:
        # eSpeak exposes pitch/voice variants as a useful guide fallback; it remains synthetic, not production voice acting.
        voice_name = lang
        proc=subprocess.run([exe,"-v",voice_name,"-s",str(speed),"-p",str(pitch),"--stdout",text],capture_output=True)
        if proc.returncode or not proc.stdout.startswith(b"RIFF"):
            proc=subprocess.run([exe,"-v",lang,"-s",str(speed),"-p",str(pitch),"--stdout",text],capture_output=True)
        if proc.returncode or not proc.stdout.startswith(b"RIFF"):
            raise RuntimeError("eSpeak guide voice could not be generated.")
        target.write_bytes(proc.stdout)
    elif sys.platform == "darwin" and shutil.which("say"):
        aiff=target.with_suffix(".aiff")
        voice_name="Samantha" if profile.get("genderPresentation")=="female" else "Alex"
        subprocess.run(["say","-v",voice_name,"-o",str(aiff),text],check=True,capture_output=True)
        subprocess.run([shutil.which("ffmpeg") or "ffmpeg","-y","-v","error","-i",str(aiff),str(target)],check=True,capture_output=True)
        aiff.unlink(missing_ok=True)
    elif os.name == "nt" and shutil.which("powershell"):
        # SAPI uses an installed Windows voice; it does not require a downloaded model or .env.
        ps=workdir/"sapi_speech.ps1"
        ps.write_text(
            "param([string]$Text,[string]$Out)\n"
            "Add-Type -AssemblyName System.Speech\n"
            "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
            "$s.SetOutputToWaveFile($Out)\n"
            "$s.Speak($Text)\n"
            "$s.Dispose()\n",
            encoding="utf-8"
        )
        subprocess.run(["powershell","-NoProfile","-ExecutionPolicy","Bypass","-File",str(ps),"-Text",text,"-Out",str(target)],check=True,capture_output=True)
        ps.unlink(missing_ok=True)
    else:
        raise RuntimeError("No offline speech engine is available. Install Piper/eSpeak or connect a TTS provider; NEXORA will not fabricate dialogue audio.")
    if not target.exists() or target.stat().st_size<1024: raise RuntimeError("System voice engine returned an empty audio file.")
    try: return read_audio(target)
    finally: target.unlink(missing_ok=True)

def render_voice(project: dict, project_path: Path, workdir: Path, duration: float, cli_voiceover: str|None, cli_voice_engine: str|None = None):
    cfg=project.get("audio",{})
    voiceover=cli_voiceover or cfg.get("voiceoverPath")
    if voiceover:
        source=Path(voiceover)
        if not source.is_absolute(): source=(project_path.parent/source).resolve()
        if not source.exists(): raise RuntimeError(f"Voiceover file not found: {source}")
        audio=read_audio(source)
        if rms(audio)<0.002: raise RuntimeError("Voiceover track is effectively silent.")
        return audio, 0, "uploaded-voiceover", [f"Original voiceover used without time-stretching: {source}"], []
    lines=[line for scene in project.get("scenes",[]) for line in scene.get("dialogue",[]) if str(line.get("text","")).strip()]
    voice_required=bool(cfg.get("voiceRequired",bool(lines)))
    if not lines:
        if voice_required: raise RuntimeError("Dialogue is required but project.scenes[].dialogue contains no spoken lines.")
        return np.zeros((int(duration*SR),2),dtype=np.float32),0,"none",[], []
    mode=str(cfg.get("mode","tts"))
    engine=(cli_voice_engine or cfg.get("voiceEngine") or "auto").lower()
    allow_guide=bool(cfg.get("allowGuideVoice",False)) or os.getenv("NEXORA_ALLOW_GUIDE_VOICE","").lower() in ("1","true","yes") or engine=="espeak"
    if mode=="voiceover":
        raise RuntimeError("audio.mode='voiceover' but no voiceoverPath/--voiceover was supplied.")
    if engine=="none" and voice_required:
        raise RuntimeError("Voice engine disabled but this project requires dialogue. Upload a voiceover or enable TTS.")
    chars={c.get("characterId"):c for c in project.get("characters",[])}
    # Scene absolute start times come from shot startSeconds when available, otherwise sequential duration.
    scene_starts={}; cursor=0.0
    for scene in project.get("scenes",[]):
        starts=[float(sh.get("startSeconds")) for sh in scene.get("shots",[]) if sh.get("startSeconds") is not None]
        scene_starts[scene.get("sceneId")]=min(starts) if starts else cursor
        cursor=max(cursor,scene_starts[scene.get("sceneId")]+sum(float(sh.get("durationSeconds",0)) for sh in scene.get("shots",[])))
    voice=np.zeros((int(duration*SR),2),dtype=np.float32)
    count=0; used=set(); warnings=[]; per_scene_cursor={}; schedule=[]
    for scene in project.get("scenes",[]):
        dialogue=scene.get("dialogue",[])
        if not dialogue: continue
        scene_start=scene_starts.get(scene.get("sceneId"),0.0)
        scene_len=sum(float(sh.get("durationSeconds",0)) for sh in scene.get("shots",[]))
        for idx,line in enumerate(dialogue):
            character=chars.get(line.get("characterId"),{})
            # Voice selection follows the actual dialogue language, not only the character's default locale.
            character_for_line=dict(character)
            voice_profile=dict(character.get("voice",{}))
            voice_profile["language"]=str(line.get("language",cfg.get("voiceoverLanguage","id-ID")))
            character_for_line["voice"]=voice_profile
            text=str(line.get("text","")).strip()
            if not text: continue
            if "startSeconds" in line:
                start=float(line["startSeconds"])
            else:
                start=per_scene_cursor.get(scene.get("sceneId"), scene_start+min(.35,max(0.0,scene_len*.08)))
            try:
                has_remote=bool(os.getenv("NEXORA_TTS_ENDPOINT"))
                piper_model,_=piper_model_for(character_for_line)
                has_piper=bool(piper_model and Path(piper_model).exists())
                if engine in ("auto", "remote") and has_remote:
                    speech=remote_tts(text,character,line,workdir); provider="remote-tts"
                elif engine in ("auto", "piper") and has_piper:
                    speech=piper_tts(text,workdir,character_for_line,line); provider="piper"
                elif engine=="remote":
                    raise RuntimeError("NEXORA_TTS_ENDPOINT is not configured.")
                elif engine=="piper":
                    raise RuntimeError(f"Piper model is not configured or missing for {character.get('name','speaker')}. Set PIPER_MODEL or PIPER_MODEL_{str(character.get('characterId','character')).upper().replace('-','_')}.")
                elif engine=="espeak" and allow_guide:
                    speech=espeak_guide(text,line.get("language","id-ID"),character,workdir,line); provider="espeak-guide"
                elif allow_guide:
                    speech=espeak_guide(text,line.get("language","id-ID"),character,workdir,line); provider="espeak-guide"
                else:
                    raise RuntimeError(
                        "No speech engine is available. Run the bundled runtime setup to download a Piper neural voice, "
                        "install eSpeak/eSpeak-NG for a synthetic guide voice, or supply a recorded dialogue track."
                    )
            except Exception as exc:
                raise RuntimeError(f"Dialogue '{line.get('dialogueId',text[:24])}' was not voiced: {exc}") from exc
            start_i=max(0,int(start*SR)); end_i=start_i+len(speech)
            if end_i>len(voice):
                raise RuntimeError(
                    f"Dialogue '{line.get('dialogueId','')}' ends at {end_i/SR:.2f}s beyond project duration {duration:.2f}s. "
                    "Increase targetDurationSeconds or move the dialogue earlier."
                )
            # 80 ms linear edge fade prevents clicks without changing speech rate.
            nfade=min(int(.025*SR),len(speech)//4)
            if nfade>0:
                speech=speech.copy()
                speech[:nfade]*=np.linspace(0,1,nfade,dtype=np.float32)[:,None]
                speech[-nfade:]*=np.linspace(1,0,nfade,dtype=np.float32)[:,None]
            voice[start_i:end_i]+=speech
            count+=1; used.add(provider)
            schedule.append({"dialogueId":line.get("dialogueId"),"characterId":line.get("characterId"),
                             "text":text,"language":line.get("language","id-ID"),
                             "startSeconds":round(start_i/SR,4),"endSeconds":round(end_i/SR,4),"provider":provider})
            per_scene_cursor[scene.get("sceneId")]=end_i/SR+.18
    if count==0 or rms(voice)<0.002:
        raise RuntimeError("No audible dialogue was produced. Refusing to build a music-only video when dialogue is expected.")
    return voice,count,"+".join(sorted(used)),warnings,schedule

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project",required=True); ap.add_argument("--voiceover"); ap.add_argument("--music-file", help="User-supplied background music; used instead of procedural score."); ap.add_argument("--voice-engine",choices=["auto","remote","piper","espeak","none"])
    args=ap.parse_args()
    project_path=Path(args.project).resolve()
    project=json.loads(project_path.read_text(encoding="utf-8"))
    root=Path(__file__).resolve().parents[1]
    duration=float(project["production"]["targetDurationSeconds"])
    temp=project_path.parent/"audio"/"tmp"; temp.mkdir(parents=True,exist_ok=True)
    audio_dir=project_path.parent/"audio"; audio_dir.mkdir(parents=True,exist_ok=True)
    voice,voice_count,voice_mode,warnings,schedule=render_voice(project,project_path,temp,duration,args.voiceover,args.voice_engine)
    music_ref=args.music_file or project.get("audio",{}).get("musicPath")
    if music_ref:
        music_source=Path(music_ref)
        if not music_source.is_absolute(): music_source=(project_path.parent/music_source).resolve()
        if not music_source.exists(): raise RuntimeError(f"Uploaded background music not found: {music_source}")
        music=fit_music_track(read_audio(music_source),int(duration*SR))
        music_mode="uploaded-music"
        warnings.append(f"User-supplied background music used without time-stretching: {music_source}")
    else:
        music=make_score(duration,str(project.get("audio",{}).get("musicMood","cinematic adventure")))
        music_mode="procedural-original-score"
    motion_path=project_path.parent/"animation"/"motion_plan.json"
    motion_scenes=json.loads(motion_path.read_text(encoding="utf-8")).get("scenes",[]) if motion_path.exists() else []
    sfx=make_sfx(duration,project.get("scenes",[]),motion_scenes)
    write_wav(audio_dir/"voice_track.wav",voice)
    (audio_dir/"voice_schedule.json").write_text(json.dumps({"voiceMode":voice_mode,"lines":schedule},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    write_wav(audio_dir/"music_track.wav",music)
    write_wav(audio_dir/"sfx_track.wav",sfx)
    (audio_dir/"audio_source.json").write_text(json.dumps({"voiceMode":voice_mode,"voiceLinesRendered":voice_count,"voiceRequired":bool(project.get("audio",{}).get("voiceRequired",True)),"musicMode":music_mode,"musicSource":str(music_ref) if music_ref else None,"warnings":warnings},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    # Mixing is a separate, deterministic stage with a measured -6 dB music/voice relationship.
    mix_cmd=[os.sys.executable,str(root/"scripts/mix.py"),"--voice",str(audio_dir/"voice_track.wav"),"--music",str(audio_dir/"music_track.wav"),"--sfx",str(audio_dir/"sfx_track.wav"),"--out",str(audio_dir/"audio_master.wav"),"--music-db",str(project.get("audio",{}).get("musicToVoiceDb",-6.0)),"--sfx-db",str(project.get("audio",{}).get("sfxToVoiceDb",-6.0))]
    if voice_count==0 and voice_mode=="none" and not bool(project.get("audio",{}).get("voiceRequired",False)):
        mix_cmd.append("--allow-instrumental")
    subprocess.run(mix_cmd,check=True)
    report=json.loads((audio_dir/"mix_report.json").read_text(encoding="utf-8"))
    report.update({"sampleRate":SR,"durationSeconds":duration,"voiceLinesRendered":voice_count,"voiceMode":voice_mode,"musicMode":music_mode,"musicGenerated":True,"soundEffectsGenerated":True,"audioStreamReady":True,"voiceSourceIsUnstretched":True,"musicSourceIsUnstretched":True})
    (audio_dir/"audio_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__": main()
