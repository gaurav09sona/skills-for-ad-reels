#!/usr/bin/env python3
"""Check whether NEXORA can build dialogue, procedural worlds and actual 3D MP4s."""
import json, os, platform, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def tool(name,arg):
    path=shutil.which(name)
    if not path:return {"available":False,"path":None}
    try:
        p=subprocess.run([path,arg],capture_output=True,text=True,timeout=8)
        line=(p.stdout or p.stderr).splitlines()[0] if (p.stdout or p.stderr) else "installed"
    except Exception:line="installed; version query unavailable"
    return {"available":True,"path":path,"version":line}

def package(name):
    manifest=ROOT/'node_modules'/name/'package.json'
    if not manifest.exists():return {"available":False,"version":None}
    try:return {"available":True,"version":json.loads(manifest.read_text(encoding='utf-8')).get('version')}
    except Exception:return {"available":True,"version":"unknown"}

def main():
    node=tool('node','--version'); npm=tool('npm','--version')
    try: node_major=int(str(node.get('version','')).lstrip('v').split('.')[0])
    except Exception: node_major=0
    node_supported=node_major>=22
    ffmpeg=tool(os.getenv('FFMPEG_BIN','ffmpeg'),'-version'); ffprobe=tool(os.getenv('FFPROBE_BIN','ffprobe'),'-version')
    chrome_path=os.getenv('CHROME_BIN','').strip()
    if chrome_path and Path(chrome_path).exists():chrome={"available":True,"path":chrome_path,"version":"configured CHROME_BIN"}
    else: chrome=tool('chromium','--version') if shutil.which('chromium') else tool('google-chrome','--version')
    three=package('three'); playwright=package('playwright'); three_vrm=package('@pixiv/three-vrm'); three_vrm_animation=package('@pixiv/three-vrm-animation')
    try:import numpy; numpy_ok=True
    except Exception:numpy_ok=False
    try:import whisper; whisper_ok=True
    except Exception:whisper_ok=False
    try:import mediapipe; mediapipe_ok=True
    except Exception:mediapipe_ok=False
    try:import cv2; opencv_ok=True
    except Exception:opencv_ok=False
    try:import PIL; pillow_ok=True
    except Exception:pillow_ok=False
    voices=ROOT/'models'/'voices'
    piper_models=sorted(str(p) for p in voices.glob('*.onnx')) if voices.exists() else []
    piper=tool(os.getenv('PIPER_EXECUTABLE','piper'),'--version')
    try:
        import importlib.util
        piper_python=importlib.util.find_spec('piper') is not None
    except Exception:piper_python=False
    tts_endpoint=bool(os.getenv('NEXORA_TTS_ENDPOINT'))
    runway_api=bool(os.getenv('RUNWAYML_API_SECRET') or os.getenv('RUNWAY_API_KEY'))
    openai_api=bool(os.getenv('OPENAI_API_KEY'))
    neural_voice=bool(piper_models) or bool(piper['available'] and piper_python)
    espeak=tool('espeak-ng','--version') if shutil.which('espeak-ng') else tool('espeak','--version')
    speech_ready=neural_voice or tts_endpoint or bool(espeak['available'])
    gltf_addons=all((ROOT/p).exists() for p in ['web/lib/examples/jsm/loaders/GLTFLoader.js','web/lib/examples/jsm/utils/BufferGeometryUtils.js','web/lib/three-vrm.module.js','web/lib/three-vrm-animation.module.js'])
    rhubarb_path=os.getenv('RHUBARB_BIN','').strip() or shutil.which('rhubarb')
    rhubarb=tool(rhubarb_path,'--version') if rhubarb_path else {"available":False,"path":None}
    davinci=tool('resolve','--version') if shutil.which('resolve') else {'available':False,'path':None}
    pose_model=ROOT/'models'/'mocap'/'pose_landmarker_full.task'
    browser_ready=bool(node_supported and three['available'] and playwright['available'] and chrome['available'] and gltf_addons)
    base_ready=bool(ffmpeg['available'] and ffprobe['available'] and numpy_ok and pillow_ok)
    report={"version":"1.9.0","python":sys.version.split()[0],"platform":platform.platform(),"dependencies":{
      "node":node,"node22OrNewer":node_supported,"npm":npm,"threePackage":three,"playwrightPackage":playwright,"threeVRMPackage":three_vrm,"threeVRMAnimationPackage":three_vrm_animation,"chromium":chrome,"gltfAndVRMAddonDependenciesCopied":gltf_addons,"rhubarbLipSync":rhubarb,
      "ffmpeg":ffmpeg,"ffprobe":ffprobe,"numpy":numpy_ok,"Pillow":pillow_ok,"WhisperASR":whisper_ok,"MediaPipe":mediapipe_ok,"OpenCV":opencv_ok,"MediaPipePoseModelPresent":pose_model.exists(),"PiperCLI":piper,"PiperPythonModule":piper_python,"PiperVoiceModels":piper_models,"piperIndonesianModelPresent":any(Path(v).name.lower().startswith('id_id') for v in piper_models),"configuredTTS":tts_endpoint,"eSpeakGuide":espeak,"RunwayAPIConfigured":runway_api,"OpenAIImageAPIConfigured":openai_api,"RhubarbLipSync":rhubarb,"DaVinciResolveExecutable":davinci},
      "capabilities":{"audioMixing":base_ready,"threeJs3DFrameRendering":browser_ready,"naturalDialogueConfigured":neural_voice or tts_endpoint,"fallbackDialogueAvailable":bool(espeak['available']),"audioDialoguePathAvailable":speech_ready,"WhisperTranscription":whisper_ok,"RhubarbMouthCues":bool(rhubarb['available']),"MediaPipeMotionCapture":mediapipe_ok and opencv_ok and pose_model.exists(),"RunwayImageVideoGeneration":runway_api,"OpenAIImageGeneration":openai_api,"DaVinciFCPXMLExport":True,"DaVinciInstalled":bool(davinci['available']),"proceduralCharactersAvailable":True,"proceduralWorldsAvailable":True,"combatMotionPlannerAvailable":True,"phonemeLipSyncAvailable":bool(rhubarb['available'])},
      "readyForLocal3DProduction":bool(base_ready and browser_ready and speech_ready),"notes":[]}
    if not node_supported:report['notes'].append('Node.js 22 or newer is required by the pinned Playwright runtime.')
    if not browser_ready:report['notes'].append('Install Three.js, VRM packages, Playwright Chromium and copy loader modules by running scripts/setup_runtime.sh (network access is needed for package/model downloads).')
    if not speech_ready:report['notes'].append('No dialogue engine found. Runtime setup will try Piper neural voices; install eSpeak/eSpeak-NG as a fallback if offline model download is unavailable.')
    elif not neural_voice and not tts_endpoint:report['notes'].append('Only synthetic system guide speech is available; neural TTS model is not installed.')
    if not any(Path(v).name.lower().startswith('id_id') for v in piper_models):report['notes'].append('No local Indonesian Piper model is installed. Indonesian dialogue uses a system guide voice unless the user provides audio or a licensed TTS connector.')
    if not rhubarb['available']:report['notes'].append('Rhubarb is optional; run scripts/install_rhubarb.py or use timestamped visemes/transcript fallback.')
    if not whisper_ok:report['notes'].append('Whisper ASR not installed. Optional: bash scripts/install_optional_tools.sh whisper; model downloads on first use.')
    if not (mediapipe_ok and opencv_ok and pose_model.exists()):report['notes'].append('Motion capture is optional. Install scripts/install_optional_tools.sh mocap and provide models/mocap/pose_landmarker_full.task.')
    if not runway_api:report['notes'].append('Runway image/video generation not configured. Use a connected provider or inject API credential into secure runtime; API usage may cost credits.')
    if not openai_api:report['notes'].append('OpenAI image generation not configured. Use a connected provider or inject API credential into secure runtime; API usage may cost credits.')
    report['notes'].append('DaVinci Resolve handoff is provided as FCPXML; opening/importing in Resolve is a user-side action unless Resolve scripting is separately configured.')
    if not base_ready:report['notes'].append('Install FFmpeg, ffprobe, NumPy and Pillow to enable audio mixing and frame rendering.')
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 0 if base_ready and browser_ready else 2
if __name__=='__main__':raise SystemExit(main())
