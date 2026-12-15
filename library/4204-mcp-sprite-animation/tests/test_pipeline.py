import importlib.util
import json
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from PIL import Image, ImageDraw

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'sprite_pipeline.py'
spec = importlib.util.spec_from_file_location('pipeline', SCRIPT)
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        frames = self.root / 'frames'
        frames.mkdir()
        times = [0.0, 0.04, 0.12, 0.20, 0.24]
        records = []
        for index, time in enumerate(times):
            frame = Image.new('RGBA', (64, 32))
            draw = ImageDraw.Draw(frame)
            draw.rectangle((10 + index, 5, 25 + index, 24), fill=(200, 80, 30, 255))
            draw.rectangle((16 + index, 10, 18 + index, 14), fill=(0, 0, 0, 0))
            frame.save(frames / f'{index}.png')
            records.append({'index': index, 'file': f'frames/{index}.png', 'timeSeconds': time,
                            'durationSeconds': (times[index+1] if index < 4 else 0.32) - time})
        self.inspection = self.root / 'inspection.json'
        pipeline.write_json(self.inspection, {'sourceVideo': 'fixture.mp4', 'sourceSha256': 'test-fixture',
            'canvas': {'w': 64, 'h': 32}, 'frameCount': 5, 'durationSeconds': 0.32, 'frames': records})

    def select(self, frames='0,2,4', end=5, suffix='selection'):
        out = self.root / suffix
        pipeline.prepare(Namespace(inspection=str(self.inspection), frames=frames, end_frame=end, columns=2, out=str(out)))
        return out

    def pack(self, selection, alpha=None, suffix='export', **overrides):
        opts = dict(manifest=str(selection / 'selection.json'), alpha_sheet=str(alpha or selection / 'source-sheet.png'),
                    name='walk', cell=(32, 32), origin='16,24', fps=None, no_loop=False, out=str(self.root / suffix))
        opts.update(overrides)
        return pipeline.package(Namespace(**opts))

    def test_variable_timing_and_exclusive_endpoint(self):
        selection = self.select()
        data = pipeline.read_json(selection / 'selection.json')
        self.assertEqual([f['durationMs'] for f in data['frames']], [120, 120, 80])
        self.assertEqual(data['durationMs'], 320)
        self.assertEqual([f['sourceFrameIndex'] for f in data['frames']], [0, 2, 4])

    def test_rejects_duplicate_reversed_and_outside_selection(self):
        for i, (frames, end) in enumerate([('0,0,2', 5), ('2,0', 5), ('0,8', 9), ('0,2', 2), ('-1,2', 5)]):
            with self.subTest(frames=frames), self.assertRaises(ValueError):
                self.select(frames, end, f'bad-{i}')

    def test_pack_retains_alpha_holes_and_shared_canvas_without_stretch(self):
        selection = self.select()
        self.pack(selection)
        out = self.root / 'export'
        self.assertTrue(Path(str(out) + '.zip').is_file())
        data = pipeline.read_json(out / 'walk.json')
        self.assertEqual(data['animation']['resize'], {'scale': 0.5, 'offset': [0, 8], 'resizedCanvas': [32, 16]})
        self.assertEqual(data['animation']['durationMs'], 320)
        self.assertEqual(len(data['frames']), 3)  # Fourth grid cell is padding.
        for j, source_i in enumerate([0, 2, 4]):
            with Image.open(out / 'frames-native' / f'walk_{j:02d}.png') as native:
                with Image.open(self.root / 'frames' / f'{source_i}.png') as original:
                    self.assertEqual(native.tobytes(), original.tobytes())
            with Image.open(out / 'frames' / f'walk_{j:02d}.png') as exported:
                self.assertEqual(exported.size, (32, 32))
                self.assertEqual(exported.getpixel((0, 0))[3], 0)
                self.assertEqual(exported.getpixel((8 + source_i // 2, 14))[3], 0)
        with Image.open(out / 'walk-sheet.png') as atlas:
            self.assertEqual(atlas.size, (64, 64))
            self.assertIsNone(atlas.crop((32, 32, 64, 64)).getbbox())

    def test_rejects_empty_or_opaque_occupied_cells(self):
        selection = self.select()
        for status in ['empty', 'opaque']:
            with Image.open(selection / 'source-sheet.png') as raw:
                sheet = raw.copy()
            sheet.paste(Image.new('RGBA', (64, 32), (0, 0, 0, 0 if status == 'empty' else 255)), (64, 0))
            file = self.root / f'{status}.png'
            sheet.save(file)
            with self.assertRaises(ValueError):
                self.pack(selection, file, suffix=status)

    def test_rejects_geometry_changes(self):
        selection = self.select()
        file = self.root / 'resized.png'
        Image.new('RGBA', (128, 128)).save(file)
        with self.assertRaises(ValueError):
            self.pack(selection, file)

    def test_no_overwrite_and_no_loop(self):
        selection = self.select()
        self.pack(selection, no_loop=True)
        with Image.open(self.root / 'export' / 'preview.gif') as preview:
            self.assertNotIn('loop', preview.info)
        with self.assertRaises(ValueError):
            self.pack(selection)

    def test_fixed_fps_uses_cumulative_rounding(self):
        selection = self.select()
        self.pack(selection, fps=12)
        data = pipeline.read_json(self.root / 'export' / 'walk.json')
        self.assertEqual(sum(f['duration'] for f in data['frames'].values()), 250)
        self.assertEqual(data['animation']['durationMs'], 250)

    def test_default_origin_is_explicitly_unverified(self):
        selection = self.select()
        self.pack(selection, origin=None)
        data = pipeline.read_json(self.root / 'export' / 'walk.json')
        self.assertIn('unverified', data['animation']['origin']['basis'])


if __name__ == '__main__':
    unittest.main()
