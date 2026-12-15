#!/usr/bin/env python3
"""Mix voice + music + SFX with measured relative loudness and a safety peak cap."""
import argparse, json, wave
from pathlib import Path
import numpy as np

def read(path):
    with wave.open(str(path),"rb") as w:
        ch=w.getnchannels(); sw=w.getsampwidth(); sr=w.getframerate(); n=w.getnframes(); raw=w.readframes(n)
    if sw!=2: raise ValueError(f"Expected 16-bit PCM WAV: {path}")
    x=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768.0
    return x.reshape(-1,ch),sr
def gated_rms(x):
    mono=x.mean(axis=1) if x.ndim==2 else x
    frame=max(1,int(0.10*48000)); vals=[]
    for i in range(0,len(mono),frame):
        s=mono[i:i+frame]
        if len(s): vals.append(float(np.sqrt(np.mean(s*s))))
    vals=np.asarray(vals)
    if not len(vals): return 0.0
    gate=max(float(vals.max())*.12,10**(-45/20))
    active=vals[vals>=gate]
    return float(np.sqrt(np.mean(active**2))) if len(active) else 0.0
def resize(x,n):
    if len(x)>=n:return x[:n]
    return np.pad(x,((0,n-len(x)),(0,0)))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--voice",required=True);ap.add_argument("--music",required=True);ap.add_argument("--sfx",required=True);ap.add_argument("--out",required=True)
    ap.add_argument("--music-db",type=float,default=-6.0);ap.add_argument("--sfx-db",type=float,default=-6.0);ap.add_argument("--allow-instrumental",action="store_true")
    a=ap.parse_args()
    v,sv=read(a.voice);m,sm=read(a.music);s,ss=read(a.sfx)
    if len({sv,sm,ss})!=1:raise SystemExit("Voice/music/SFX sample rates differ.")
    if v.shape[1]!=2 or m.shape[1]!=2 or s.shape[1]!=2:raise SystemExit("All tracks must be stereo.")
    vr=gated_rms(v); vp=float(np.max(np.abs(v))) if v.size else 0
    n=max(len(v),len(m),len(s)); v=resize(v,n);m=resize(m,n);s=resize(s,n)
    mr=gated_rms(m);sr=gated_rms(s)
    if vr<.002 or vp<.01:
        if not a.allow_instrumental:
            raise SystemExit("Voice stem is silent or too quiet. Provide a real voiceover or working TTS; no silent-dialogue render allowed.")
        # Instrumental-only jobs are explicit; use fixed conservative gains, not a fake voice reference.
        mg=min(0.48,0.55/max(float(np.max(np.abs(m))),1e-8))
        sg=min(0.55,0.40/max(float(np.max(np.abs(s))),1e-8))
    else:
        mg=10**(a.music_db/20)*vr/max(mr,1e-8)
        sg=10**(a.sfx_db/20)*vr/max(sr,1e-8)
        # Cap SFX peaks to 70% of the voice peak before mix.
        sfx_peak=float(np.max(np.abs(s))) if s.size else 0
        if sfx_peak>0: sg=min(sg,(vp*.70)/sfx_peak)
    mixed=v + m*mg + s*sg
    peak=float(np.max(np.abs(mixed))) if mixed.size else 0
    master_gain=min(1.0,.98/max(peak,1e-9))
    mixed*=master_gain
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    pcm=(np.clip(mixed,-1,1)*32767).astype(np.int16)
    with wave.open(str(out),"wb") as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sv);w.writeframes(pcm.tobytes())
    final_v=v*master_gain;final_m=m*mg*master_gain;final_s=s*sg*master_gain
    v_rms=gated_rms(final_v);m_rms=gated_rms(final_m);s_rms=gated_rms(final_s)
    report={"sampleRate":sv,"durationSeconds":round(n/sv,3),"voiceRms":round(v_rms,6),"voicePeak":round(vp*master_gain,6),
        "musicRms":round(m_rms,6),"sfxRms":round(s_rms,6),"musicVsVoiceDb":round(20*np.log10(max(m_rms,1e-9)/max(v_rms,1e-9)),2),
        "sfxVsVoiceDb":round(20*np.log10(max(s_rms,1e-9)/max(v_rms,1e-9)),2),"musicGain":round(float(mg*master_gain),6),
        "sfxGain":round(float(sg*master_gain),6),"masterLinearSafetyGain":round(float(master_gain),6),
        "voiceSourceUnstretched":True,"voiceReferenceAvailable":bool(vr>=.002 and vp>=.01),"mixPolicy":"music/SFX -6 dB against voice when voice exists; conservative fixed gains for explicit instrumental-only projects; no sidechain ducking; linear safety gain only"}
    Path(out.parent/"mix_report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))
if __name__=="__main__":main()
