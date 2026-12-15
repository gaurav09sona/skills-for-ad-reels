import json
from pathlib import Path
import tempfile
import unittest

from identity_v5 import REGISTRY,POSES,HAIR,identity,check_identity,look_at,sample,pose_weights
from face_v5 import draw_face,save_atlas


class CharacterV5Test(unittest.TestCase):
    def test_registry_and_feature_coverage(self):
        for identity in REGISTRY.values():
            self.assertEqual(check_identity(identity),[],identity["id"])
        self.assertGreaterEqual(len(REGISTRY),12)
        self.assertGreaterEqual(len(POSES)-3,30)
        self.assertGreaterEqual(len(set(HAIR["male"])),20)
        self.assertGreaterEqual(len(set(HAIR["female"])),15)
        for attr in ("headShape","eyeShape","eyebrowShape","mouthShape","pupilShape"):
            self.assertGreaterEqual(len({d[attr] for d in REGISTRY.values()}),4,attr)

    def test_invalid_identity(self):
        self.assertTrue(check_identity(REGISTRY["doni"] | {"eyeSpacing": .9}))
        self.assertTrue(check_identity(REGISTRY["doni"] | {"hairstyleId": "missing"}))
        self.assertTrue(check_identity(REGISTRY["doni"] | {"body": {"height": 1}}))

    def test_outfit_edit_does_not_mutate_registered_identity(self):
        baseline=identity("doni")
        changed=identity("doni")
        changed["body"]["outfit"]="cardigan"
        self.assertEqual(identity("doni"),baseline)
        pose=sample([(0,"confused",1)],0)
        self.assertEqual(draw_face(96,baseline,pose).tobytes(),draw_face(96,changed,pose).tobytes())

    def test_blending_and_abs_frame_stability(self):
        keys=[(0,"neutral",1),(10,"happy",.7),(20,"sad",1)]
        self.assertAlmostEqual(sum(pose_weights(keys,5).values()),1)
        self.assertEqual(pose_weights(keys,5),{"neutral":.65,"happy":.35})
        options=dict(blinks=((7,2,(0,)),),gaze=look_at((2,-1,0)),brows=(.03,0))
        frames={f:sample(keys,f,**options) for f in (0,5,7,13,20)}
        self.assertEqual(frames,{f:sample(keys,f,**options) for f in (20,13,7,5,0)})
        self.assertEqual(frames[7]["eye"][0],0)
        self.assertGreater(frames[7]["eye"][1],.5)
        self.assertEqual(frames[7]["gaze"],(1,0))

    def test_raster_and_atlas_contract(self):
        states=("neutral","happy","shocked","crying")
        poses={s:sample([(0,s,1)],0) for s in states}
        renders={s:draw_face(128,REGISTRY["doni"],state).tobytes() for s,state in poses.items()}
        self.assertEqual(len(set(renders.values())),len(states))
        self.assertNotEqual(renders["neutral"],draw_face(128,REGISTRY["emak"],poses["neutral"]).tobytes())
        self.assertNotEqual(renders["happy"],draw_face(128,REGISTRY["doni"],sample([(0,"happy",1)],0,eyelids=(0,1))).tobytes())
        with tempfile.TemporaryDirectory() as path:
            atlas=Path(path)/"test.png"
            save_atlas(atlas,REGISTRY["doni"],states,128)
            tiles=json.loads(atlas.with_suffix(".json").read_text(encoding="utf-8"))["tiles"]
            self.assertEqual(list(tiles),list(states))
            self.assertTrue(all(0<v<1 for state in states for v in tiles[state]["uv_blender"]))


if __name__=="__main__":
    unittest.main()
