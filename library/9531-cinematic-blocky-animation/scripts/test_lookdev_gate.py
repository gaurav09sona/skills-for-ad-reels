import unittest, tempfile
from pathlib import Path
from lookdev_gate import validate, VIEWS, CHECKS
class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.base=Path(self.tmp.name)
        self.data={'version':2,'reviewer':'test','renderer_settings':'test config','views':{},'checks':{}}
        # File existence only, not image decode or beauty: synthetic fixtures.
        for k in VIEWS:
            name=k+'.png'; (self.base/name).write_bytes(b'fixture'); self.data['views'][k]=name
        for k in CHECKS: self.data['checks'][k]={'status':'pass','finding':'test finding','evidence':['hero_front.png']}
    def tearDown(self): self.tmp.cleanup()
    def test_complete(self): self.assertEqual(validate(self.data,self.base),[])
    def test_fail_blocks(self): self.data['checks'][CHECKS[0]]['status']='fail'; self.assertTrue(validate(self.data,self.base))
    def test_unverified_blocks(self): self.data['checks'][CHECKS[1]]['status']='unverified'; self.assertTrue(validate(self.data,self.base))
    def test_missing_view(self): self.data['views'][VIEWS[1]]='missing.png'; self.assertTrue(validate(self.data,self.base))
    def test_duplicate_view(self): self.data['views'][VIEWS[1]]=self.data['views'][VIEWS[0]]; self.assertTrue(validate(self.data,self.base))
    def test_missing_finding(self): self.data['checks'][CHECKS[2]]['finding']=''; self.assertTrue(validate(self.data,self.base))
    def test_bad_evidence(self): self.data['checks'][CHECKS[3]]['evidence']=['not.png']; self.assertTrue(validate(self.data,self.base))
if __name__=='__main__': unittest.main()
