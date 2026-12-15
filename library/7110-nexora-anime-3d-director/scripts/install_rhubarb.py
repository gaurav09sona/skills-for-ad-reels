#!/usr/bin/env python3
"""Install Rhubarb Lip Sync 1.14.0 from its official GitHub release, if supported."""
import platform, shutil, subprocess, sys, tempfile, urllib.request, zipfile
from pathlib import Path
VERSION='1.14.0'
ASSETS={
 ('Linux','x86_64'):f'https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v{VERSION}/Rhubarb-Lip-Sync-{VERSION}-Linux.zip',
 ('Windows','AMD64'):f'https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v{VERSION}/Rhubarb-Lip-Sync-{VERSION}-Windows.zip',
 ('Darwin','x86_64'):f'https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v{VERSION}/Rhubarb-Lip-Sync-{VERSION}-macOS.zip',
 ('Darwin','arm64'):f'https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v{VERSION}/Rhubarb-Lip-Sync-{VERSION}-macOS.zip'
}
def main():
    if shutil.which('rhubarb'):
        print('Rhubarb already installed:',shutil.which('rhubarb'));return 0
    key=(platform.system(),platform.machine());url=ASSETS.get(key)
    if not url: print('No official binary mapping for',key,'; keep transcript/jaw-envelope fallback.');return 2
    dest=Path(__file__).resolve().parents[1]/'tools'/'rhubarb';dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        archive=Path(td)/'rhubarb.zip';print('Downloading official Rhubarb release',VERSION)
        urllib.request.urlretrieve(url,archive)
        with zipfile.ZipFile(archive) as z:z.extractall(Path(td)/'extract')
        candidates=list(Path(td,'extract').rglob('rhubarb'))+list(Path(td,'extract').rglob('rhubarb.exe'))
        if not candidates: raise RuntimeError('No rhubarb executable found inside official release archive.')
        target=dest/candidates[0].name;shutil.copy2(candidates[0],target)
    if platform.system()!='Windows':target.chmod(0o755)
    print('Installed:',target)
    print('Add this folder to PATH or run scripts/lipsync_from_audio.py with RHUBARB_BIN set to the executable path.')
    return 0
if __name__=='__main__':raise SystemExit(main())
