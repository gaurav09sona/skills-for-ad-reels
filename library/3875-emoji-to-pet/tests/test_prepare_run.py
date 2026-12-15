"""Exercise the public CLI in fresh directories, without images or network access."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'prepare_run.py'


class PrepareRunTests(unittest.TestCase):
    def invoke(self, output, name='小鹦鹉 Polly', seed='🦜，安静的桌面伙伴'):
        return subprocess.run(
            [sys.executable, str(SCRIPT), '--name', name, '--seed', seed,
             '--output', str(output)], capture_output=True, text=True)

    def test_new_run_is_text_only_pending_and_self_contained(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'polly'
            result = self.invoke(output)
            self.assertEqual(result.returncode, 0, result.stderr)
            journal = json.loads((output / 'run.json').read_text(encoding='utf-8'))
            self.assertEqual(journal['name'], '小鹦鹉 Polly')
            self.assertEqual(journal['target'], 'legacy-8x9')
            self.assertEqual(journal['atlas'], {
                'columns': 8, 'rows': 9, 'cell_width': 192, 'cell_height': 208})
            expected = [('idle', 6), ('running-right', 8), ('running-left', 8),
                        ('waving', 4), ('jumping', 5), ('failed', 8),
                        ('waiting', 6), ('running', 6), ('review', 6)]
            self.assertEqual([(r['state'], r['frames']) for r in journal['rows']], expected)
            for index, row in enumerate(journal['rows']):
                self.assertEqual(row['row'], index)
                self.assertEqual(row['status'], 'pending')
                self.assertIsNone(row['source'])
                self.assertEqual(row['evidence'], [])
                relative = Path(row['prompt'])
                self.assertFalse(relative.is_absolute())
                self.assertNotIn('..', relative.parts)
                prompt = (output / relative).read_text(encoding='utf-8')
                self.assertIn(f"{row['frames']} distinct ordered", prompt)
                self.assertIn(f"{row['state']}.png", prompt)
            for phase in ['base', 'processing', 'validation', 'preview', 'export']:
                self.assertEqual(journal[phase]['status'], 'pending')
            self.assertEqual(journal['rights'], 'unconfirmed')
            files = [p for p in output.rglob('*') if p.is_file()]
            self.assertEqual(len(files), 11)
            self.assertEqual({p.suffix for p in files}, {'.md', '.json'})

    def test_existing_run_is_preserved_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'run'
            self.assertEqual(self.invoke(output).returncode, 0)
            before = {p.relative_to(output): p.read_bytes()
                      for p in output.rglob('*') if p.is_file()}
            result = self.invoke(output, name='Replacement')
            self.assertEqual(result.returncode, 2)
            after = {p.relative_to(output): p.read_bytes()
                     for p in output.rglob('*') if p.is_file()}
            self.assertEqual(before, after)

    def test_empty_input_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            for field in ('name', 'seed'):
                output = Path(directory) / field
                result = self.invoke(output, **{field: '   '})
                self.assertEqual(result.returncode, 2)
                self.assertFalse(output.exists())

    def test_missing_argument_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'run'
            result = subprocess.run([sys.executable, str(SCRIPT), '--output', str(output)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
