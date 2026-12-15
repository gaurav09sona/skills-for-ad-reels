"""Exercise full-size-only output and legacy command compatibility."""
import os
from pathlib import Path
import json, subprocess, sys, tempfile, unittest
from PIL import Image, ImageFont

SCRIPT = Path(__file__).with_name('render_caption_overlay.py')
FONT = Path(os.environ.get('WAWATI_FONT', 'WawaSC-Regular.otf'))

@unittest.skipUnless(FONT.is_file(), 'local Wawati SC font is required')
class CaptionOverlayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.base = self.root/'base.png'
        Image.new('RGB', (1080,1920), '#E8DFCF').save(self.base)
        box = ImageFont.truetype(str(FONT),80).getbbox('腊子口',stroke_width=2)
        self.doc = {'textStyles': {'body': {'fontFile':str(FONT),'fill':'#FFFFFF',
            'strokeColor':'#000000','strokeWidth':4,'background':None,'shadow':'none'}},
            'cues':[{'id':'C001','text':'腊子口','style':'body','fontSize':80,
                'measuredWidthPx':box[2]-box[0],'measuredHeightPx':box[3]-box[1],
                'maxWidth':920,'x':540,'y':1420}]}
        self.captions = self.root/'captions.json'
        self.captions.write_text(json.dumps(self.doc,ensure_ascii=False))

    def run_overlay(self, output, *args):
        return subprocess.run([sys.executable,str(SCRIPT),str(self.captions),
            str(self.base),'C001',str(output),*map(str,args)],capture_output=True,text=True)

    def test_outputs_only_full_size_captioned_image(self):
        output=self.root/'completed.png'
        result=self.run_overlay(output)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual({f.name for f in self.root.iterdir()},
                         {'base.png','captions.json','completed.png'})
        with Image.open(output) as im:
            self.assertEqual(im.size,(1080,1920))
            self.assertEqual(im.getpixel((0,0)),(232,223,207))
            self.assertIn((255,255,255),[color for _,color in im.crop((350,1320,730,1420)).getcolors(38000)])
            self.assertEqual(im.crop((0,1420,1080,1920)).getextrema(),
                             ((232,232),(223,223),(207,207)))

    def test_legacy_thumbnail_argument_creates_no_small_file_or_directory(self):
        ordinary=self.root/'ordinary.png';legacy=self.root/'legacy.png'
        self.assertEqual(self.run_overlay(ordinary).returncode,0)
        thumbnail=self.root/'small'/'phone.png'
        result=self.run_overlay(legacy,'--thumbnail',thumbnail)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertFalse(thumbnail.parent.exists())
        self.assertEqual(ordinary.read_bytes(),legacy.read_bytes())

    def test_base_image_is_not_overwritten(self):
        before=self.base.read_bytes()
        result=self.run_overlay(self.base)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(self.base.read_bytes(),before)

    def test_wrong_glyph_measurement_still_rejected(self):
        self.doc['cues'][0]['measuredWidthPx']+=1
        self.captions.write_text(json.dumps(self.doc,ensure_ascii=False))
        output=self.root/'invalid.png'
        result=self.run_overlay(output,'--thumbnail',self.root/'small.png')
        self.assertNotEqual(result.returncode,0)
        self.assertFalse(output.exists())
        self.assertFalse((self.root/'small.png').exists())

if __name__=='__main__':unittest.main()
