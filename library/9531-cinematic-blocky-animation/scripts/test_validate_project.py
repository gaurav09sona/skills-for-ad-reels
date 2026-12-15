import copy,json,unittest
from pathlib import Path
from validate_project import validate
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
    def setUp(self): self.d=json.loads((ROOT/'assets/examples/red-button.json').read_text())
    def test_valid(self): self.assertEqual(validate(self.d)[0],[])
    def test_gap(self): self.d['shots'][1]['start']+=1; self.assertTrue(validate(self.d)[0])
    def test_bad_actor(self): self.d['shots'][0]['actors'][0]['character']='missing'; self.assertTrue(validate(self.d)[0])
    def test_bad_path(self): self.d['assets'][0]['source']='../secret'; self.assertTrue(validate(self.d)[0])
    def test_contact(self): self.d['shots'][1]['actors'][0]['contact_frame']=150; self.assertTrue(validate(self.d)[0])
    def test_duplicate(self): self.d['assets'].append(copy.deepcopy(self.d['assets'][0])); self.assertTrue(validate(self.d)[0])
    def test_bad_shape(self): self.assertTrue(validate({'shots':42})[0])
    def test_bad_audio(self): self.d['audio']=[{'frame':360,'file':'bad.wav','gain_db':99}]; self.assertTrue(validate(self.d)[0])
    def test_unknown_target(self): self.d['shots'][0]['camera']['target']='missing'; self.assertTrue(validate(self.d)[0])
    def test_odd_width(self): self.d['format']['width']=1079; self.assertTrue(validate(self.d)[0])
if __name__=='__main__': unittest.main()
