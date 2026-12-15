#!/usr/bin/env python3
"""Analyze voice/music WAV envelopes and create frame-synced animation control data."""
import argparse, json, wave
from pathlib import Path
import numpy as np

def load_wav(path):
    with wave.open(str(path),'rb') as w:
        channels=w.getnchannels(); width=w.getsampwidth(); sr=w.getframerate(); frames=w.getnframes(); raw=w.readframes(frames)
    if width!=2: raise ValueError(f"Expected 16-bit PCM WAV: {path}")
    data=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768.0
    data=data.reshape(-1,channels).mean(axis=1)
    return data,sr

def envelope(data,sr,fps):
    samples_per=max(1,int(sr/fps)); count=int(np.ceil(len(data)/samples_per)); result=np.zeros(count,dtype=np.float32)
    for i in range(count):
        seg=data[i*samples_per:(i+1)*samples_per]
        if len(seg): result[i]=np.sqrt(np.mean(seg*seg))
    return result

def smooth(values, sr_fps, attack_ms, release_ms):
    out=np.zeros_like(values); prev=0.0
    for i,v in enumerate(values):
        ms=attack_ms if v>prev else release_ms
        alpha=1.0-np.exp(-1000.0/(max(1,ms)*sr_fps))
        prev += alpha*(float(v)-prev); out[i]=prev
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--voice',required=True); ap.add_argument('--music',required=True); ap.add_argument('--output',required=True)
    ap.add_argument('--fps',type=int,default=24); ap.add_argument('--voice-sensitivity',type=float,default=1.5)
    ap.add_argument('--music-sensitivity',type=float,default=1.1); ap.add_argument('--motion-sensitivity',type=float,default=1.2)
    ap.add_argument('--noise-floor',type=float,default=0.012); ap.add_argument('--attack-ms',type=float,default=55); ap.add_argument('--release-ms',type=float,default=190)
    ap.add_argument('--visemes')
    ap.add_argument('--schedule', help='Voice line schedule; used to isolate the active character per frame.')
    args=ap.parse_args()
    voice,srv=load_wav(Path(args.voice)); music,srm=load_wav(Path(args.music))
    vf=envelope(voice,srv,args.fps); mf=envelope(music,srm,args.fps)
    n=max(len(vf),len(mf)); vf=np.pad(vf,(0,n-len(vf))); mf=np.pad(mf,(0,n-len(mf)))
    vnorm=np.clip((vf-args.noise_floor)*args.voice_sensitivity*5.0,0,1)
    mnorm=np.clip(mf*args.music_sensitivity*4.0,0,1)
    vtrack=smooth(vnorm,args.fps,args.attack_ms,args.release_ms)
    mtrack=smooth(mnorm,args.fps,args.attack_ms,args.release_ms)
    viseme_events=[]
    if args.visemes:
        try: viseme_events=json.loads(Path(args.visemes).read_text(encoding='utf-8')).get("events",[])
        except Exception: viseme_events=[]
    voice_schedule=[]
    if args.schedule:
        schedule_data=json.loads(Path(args.schedule).read_text(encoding='utf-8'))
        voice_schedule=schedule_data.get("lines", [])
    frames=[]; previous=0.0
    for i in range(n):
        voice_level=float(vtrack[i]); music_level=float(mtrack[i]); combined=float(np.clip((voice_level*0.56+music_level*0.44)*args.motion_sensitivity,0,1))
        beat=max(0.0,music_level-previous); previous=music_level
        t=i/args.fps
        active=[e for e in viseme_events if float(e.get("startSeconds",0))<=t<float(e.get("endSeconds",0))]
        viseme=active[0].get("viseme","REST") if active else "REST"
        active_speakers=set(str(line.get("characterId")) for line in voice_schedule
                                if line.get("characterId") and float(line.get("startSeconds",0))<=t<float(line.get("endSeconds",0)))
        # Timed viseme events are also authoritative for speaker activity when the schedule only has a single full-track span.
        active_speakers.update(str(e.get("characterId")) for e in active if e.get("characterId"))
        active_speakers=sorted(active_speakers)
        frames.append({
            "frame":i,"time":round(t,4),"voiceRms":round(float(vf[i]),5),"musicRms":round(float(mf[i]),5),"viseme":viseme,"activeSpeakers":active_speakers,
            "mouthOpen":round(float(np.clip(voice_level*0.92,0,1)),4),
            "jawIntensity":round(float(np.clip(voice_level*args.motion_sensitivity,0,1)),4),
            "bodySway":round(float(0.025+voice_level*0.08+music_level*0.035),4),
            "cameraShake":round(float(max(0,music_level-0.62)*0.025),4),
            "particleEmission":round(float(0.08+combined*0.9+beat*0.25),4),
            "expressionIntensity":round(float(np.clip(voice_level*0.65+combined*0.35,0,1)),4),
            "beatPulse":round(float(np.clip(beat*2,0,1)),4)
        })
    payload={"schemaVersion":"1.0.0","source":{"voice":str(args.voice),"music":str(args.music)},"fps":args.fps,"frameCount":n,"durationSeconds":round(n/args.fps,3),"analysis":{"voiceSensitivity":args.voice_sensitivity,"musicSensitivity":args.music_sensitivity,"motionSensitivity":args.motion_sensitivity,"noiseFloor":args.noise_floor,"attackMs":args.attack_ms,"releaseMs":args.release_ms,"method":"RMS envelope with attack/release smoothing plus text-derived approximate visemes when supplied; visemes are not phoneme-accurate."},"frames":frames}
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    print(f"Motion controls generated: {out} ({n} frames @ {args.fps} FPS)")

if __name__=='__main__': main()
