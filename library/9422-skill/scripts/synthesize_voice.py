#!/usr/bin/env python3
import argparse, json, math, os, platform, shlex, shutil, subprocess, tempfile, wave
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def wav_duration(path):
    with wave.open(str(path),"rb") as w: return w.getnframes()/w.getframerate()

def run_sapi(text,out,voice,rate):
    exe=shutil.which("powershell.exe") or shutil.which("powershell") or shutil.which("pwsh")
    if not exe: raise RuntimeError("PowerShell is required for the SAPI engine")
    with tempfile.NamedTemporaryFile("w",suffix=".txt",delete=False,encoding="utf-8") as f:
        f.write(text); text_path=f.name
    try:
        cmd=[exe,"-NoProfile","-ExecutionPolicy","Bypass","-File",str(ROOT/"scripts"/"sapi_tts.ps1"),"-TextPath",text_path,"-OutputPath",str(out),"-Rate",str(rate)]
        if voice: cmd += ["-Voice",voice]
        subprocess.run(cmd,check=True)
    finally: Path(text_path).unlink(missing_ok=True)

def run_piper(text,out):
    exe=os.environ.get("PIPER_EXE",""); model=os.environ.get("PIPER_MODEL","")
    if not exe or not Path(exe).exists(): raise RuntimeError("Set PIPER_EXE to the local Piper executable")
    if not model or not Path(model).exists(): raise RuntimeError("Set PIPER_MODEL to a local .onnx voice model")
    cmd=[exe,"--model",model,"--output_file",str(out)]
    config=os.environ.get("PIPER_CONFIG","")
    if config: cmd += ["--config",config]
    subprocess.run(cmd,input=text,encoding="utf-8",check=True)

def run_command(text,out,voice):
    template=os.environ.get("HANDDRAWN_TTS_COMMAND","")
    if not template: raise RuntimeError("Set HANDDRAWN_TTS_COMMAND; see references/voice-engines.md")
    with tempfile.NamedTemporaryFile("w",suffix=".txt",delete=False,encoding="utf-8") as f:
        f.write(text); text_path=f.name
    try:
        values={"text_file":text_path,"output":str(out),"voice":voice}
        cmd=[part.format(**values) for part in shlex.split(template,posix=platform.system()!="Windows")]
        subprocess.run(cmd,check=True)
    finally: Path(text_path).unlink(missing_ok=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--project",required=True,type=Path)
    ap.add_argument("--engine",choices=["sapi","piper","command"],required=True,help="explicit offline fallback; production default is elevenlabs_project.py")
    ap.add_argument("--voice",default=None)
    ap.add_argument("--rate",type=int,default=None)
    ap.add_argument("--tail",type=float,default=.55,help="seconds after each narration")
    args=ap.parse_args()
    plan_path=args.project/"src"/"generated"/"plan.json"
    plan=json.loads(plan_path.read_text(encoding="utf-8")); fps=int(plan.get("fps",30))
    engine=args.engine
    voice=args.voice or ""
    rate=args.rate or 0
    audio_dir=args.project/"public"/"audio"; audio_dir.mkdir(parents=True,exist_ok=True)
    for scene in plan["scenes"]:
        rel=f"audio/{scene['id']}.wav"; scene["audio"]=rel
        out=args.project/"public"/scene["audio"]; out.parent.mkdir(parents=True,exist_ok=True)
        text=scene["narration"]
        if engine=="sapi": run_sapi(text,out,voice,rate)
        elif engine=="piper": run_piper(text,out)
        else: run_command(text,out,voice)
        seconds=wav_duration(out)
        scene["audioDurationSeconds"]=round(seconds,3)
        scene["durationInFrames"]=max(60,math.ceil((seconds+args.tail)*fps))
        print(f"{scene['id']}: {seconds:.2f}s -> {scene['durationInFrames']} frames")
    plan["offlineVoice"]={"engine":engine,"voice":voice,"rate":rate}
    plan_path.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__": main()
