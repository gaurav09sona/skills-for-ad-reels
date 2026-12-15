import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "analyze_photo.py"
spec = importlib.util.spec_from_file_location("analyze_photo", SCRIPT)
analyzer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analyzer)


class AnalyzePhotoTests(unittest.TestCase):
    def route(self, **overrides):
        data = {
            "subject": "portrait",
            "light": "flat",
            "motion": "still",
            "depth": "shallow",
            "reflection": False,
            "flora": False,
            "background": "indoor",
            "risks": ["face"],
            "strength": "dream-haze",
        }
        data.update(overrides)
        return analyzer.analyze_observations(analyzer.PhotoObservations(**data))

    def test_daylight_street_portrait_prefers_crowd_or_backlight(self):
        result = self.route(light="backlit", motion="walking", depth="layered", background="street")
        self.assertIn(result["primary"], {"crowd-drift", "backlit-halation"})
        self.assertIn("protect face identity", result["constraints"])

    def test_flat_indoor_selfie_avoids_invented_crowd(self):
        result = self.route(background="indoor", motion="still", depth="shallow")
        self.assertNotEqual(result["primary"], "crowd-drift")
        self.assertIn(result["primary"], {"glass-memory", "passing-gesture", "backlit-halation"})

    def test_flower_closeup_uses_floral_diffusion(self):
        result = self.route(subject="flower", flora=True, risks=[], depth="layered")
        self.assertEqual(result["primary"], "floral-diffusion")

    def test_group_with_motion_prefers_crowd_drift(self):
        result = self.route(subject="group", motion="walking", background="street", risks=["faces"])
        self.assertEqual(result["primary"], "crowd-drift")
        self.assertIn("protect all recognizable faces", result["constraints"])

    def test_product_photo_protects_geometry(self):
        result = self.route(subject="product", background="studio", risks=["geometry", "text"])
        self.assertNotEqual(result["primary"], "crowd-drift")
        self.assertIn("protect product geometry and labels", result["constraints"])

    def test_night_street_uses_reflection_when_available(self):
        result = self.route(light="night", background="street", reflection=True, depth="layered")
        self.assertEqual(result["primary"], "glass-memory")

    def test_routes_are_not_constant(self):
        routes = {
            self.route(light="backlit", motion="walking", background="street")["primary"],
            self.route(subject="flower", flora=True, risks=[])["primary"],
            self.route(subject="group", motion="walking", risks=["faces"])["primary"],
            self.route(subject="product", risks=["geometry"])["primary"],
            self.route(light="night", reflection=True)["primary"],
        }
        self.assertGreaterEqual(len(routes), 4)


    def test_default_composition_preserves_semantic_core_not_full_scene(self):
        result = self.route(background="street", depth="layered")
        self.assertEqual(result["composition"]["preservation_mode"], "semantic-core")
        self.assertLessEqual(result["composition"]["max_context_cues"], 2)

    def test_dream_haze_reserves_majority_low_information_space(self):
        result = self.route(strength="dream-haze")
        self.assertEqual(result["composition"]["negative_space_target"], "45-70%")
        self.assertEqual(result["composition"]["subject_scale"], "25-40% of frame")

    def test_composition_outputs_keep_fade_remove_instructions(self):
        result = self.route(background="street", motion="crowd", risks=["face", "text"])
        self.assertTrue(result["composition"]["keep"])
        self.assertIn("background signage", result["composition"]["fade"])
        self.assertIn("unnecessary secondary objects", result["composition"]["remove"])

    def test_identity_lock_can_preserve_more_context_when_requested(self):
        observations = analyzer.PhotoObservations(
            subject="portrait",
            light="flat",
            motion="still",
            depth="layered",
            background="street",
            risks=["face"],
            strength="dream-haze",
            fidelity="identity-lock",
        )
        result = analyzer.analyze_observations(observations)
        self.assertEqual(result["composition"]["preservation_mode"], "identity-lock")
        self.assertEqual(result["composition"]["negative_space_target"], "30-50%")

    def test_default_negative_space_is_kinetic_not_blank(self):
        result = self.route(motion="crowd", background="street", depth="layered")
        composition = result["composition"]
        self.assertEqual(composition["negative_space_mode"], "kinetic")
        self.assertEqual(composition["motion_coverage"], "35-55%")
        self.assertEqual(composition["quiet_space_target"], "15-30%")

    def test_composition_provides_three_motion_depth_layers(self):
        result = self.route(motion="walking", depth="layered")
        layers = result["composition"]["dynamic_layers"]
        self.assertGreaterEqual(len(layers), 3)
        self.assertIn("near-lens directional motion veil", layers)
        self.assertIn("midground secondary-form drag", layers)
        self.assertIn("background light and color trails", layers)

    def test_crowd_scene_retains_secondary_forms_as_motion_masses(self):
        result = self.route(subject="group", motion="crowd", background="street", risks=["faces"])
        self.assertEqual(result["composition"]["retain_secondary_motion_forms"], "2-4 large blurred forms")
if __name__ == "__main__":
    unittest.main()
