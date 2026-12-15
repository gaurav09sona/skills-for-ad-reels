import argparse, json, shutil, subprocess, sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser(); p.add_argument('--blender',help='explicit Blender executable'); a=p.parse_args(); result={}
    for tool,args in {'python':['--version'],'node':['--version'],'npm':['--version'],'blender':['--version'],'ffmpeg':['-version'],'ffprobe':['-version'],'codex':['--version']}.items():
        exe=(a.blender if tool=='blender' and a.blender else sys.executable if tool=='python' else shutil.which(tool)); entry={'path':exe,'available':False}
        if exe:
            try:
                proc=subprocess.run([exe,*args],capture_output=True,text=True,timeout=10); entry.update(available=proc.returncode==0,version=(proc.stdout or proc.stderr).splitlines()[:1],returncode=proc.returncode)
            except (OSError,subprocess.TimeoutExpired) as exc: entry['error']=str(exc)
        result[tool]=entry
    print(json.dumps(result,indent=2)); print('Discovery only: GPU, modules and rendering not tested.',file=sys.stderr)
if __name__=='__main__': main()
