# /// script
# dependencies = ["OpenEXR>=3.3", "numpy", "pillow"]
# ///
"""Turn Blender multilayer EXRs into time-aligned auxiliary video previews."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

import OpenEXR
import numpy as np
from PIL import Image, ImageDraw

root = Path(sys.argv[1])
camera = json.loads((root/'camera.json').read_text())
with tempfile.TemporaryDirectory(dir=root) as temp:
    for index, frame in enumerate(camera['frames'], 1):
        with OpenEXR.File(str(root/f'data-{index:04}.exr'), separate_channels=True) as exr:
            channels = {k: c.pixels for part in exr.parts for k,c in part.channels.items()}
            depth = channels['Depth.V']
            h,w = depth.shape
            normal = np.stack([channels['Normal.'+a] for a in 'XYZ'], axis=-1)
            objects = channels['IndexOB.V'].astype('uint32')
            pose = Image.new('RGB', (w,h))
            pen = ImageDraw.Draw(pose)
            for a,b in frame['bones']:
                pen.line([(a[0]*w,a[1]*h),(b[0]*w,b[1]*h)], fill='white',width=max(2,w//120))
            images = {
                'pose':pose,
                'depth':Image.fromarray((255/(1+depth)).astype('uint8')),
                'normals':Image.fromarray(np.clip(127.5*(normal+1),0,255).astype('uint8')),
                'segmentation':Image.fromarray(np.stack([(objects*n)%256 for n in (113,61,197)],axis=-1).astype('uint8')),
            }
            for name, image in images.items():
                image.save(Path(temp)/f'{name}-{index:04}.png')
    for name in images:
        path = Path(temp)/(name+'.mp4')
        subprocess.run(['ffmpeg','-loglevel','error','-framerate',str(camera['fps']),'-start_number','1',
                        '-i',Path(temp)/(name+'-%04d.png'),'-pix_fmt','yuv420p','-crf','14','-movflags','+faststart',path],check=True)
        path.replace(root/path.name)
