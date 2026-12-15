import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class SkillContractTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_skill_defaults_to_semantic_core_and_large_negative_space(self):
        skill = self.read("SKILL.md")
        self.assertIn("semantic-core", skill)
        self.assertIn("35–55%", skill)
        self.assertIn("15–30%", skill)
        self.assertIn("Keep / Fade / Remove", skill)

    def test_prompt_recipe_explicitly_rejects_full_background_preservation(self):
        recipes = self.read("references/prompt-recipes.md")
        self.assertIn("Do not preserve the entire background", recipes)
        self.assertIn("只严格保留", recipes)
        self.assertIn("low-information negative space", recipes)

    def test_style_system_limits_context_cues(self):
        style = self.read("references/style-system.md")
        self.assertIn("Keep one hero and no more than two context cues", style)
        self.assertIn("35–55%", style)
        self.assertIn("15–30%", style)

    def test_quality_rubric_penalizes_busy_scene_reconstruction(self):
        rubric = self.read("references/quality-rubric.md")
        self.assertIn("Negative Space and Semantic Compression", rubric)
        self.assertIn("literal full-scene reconstruction", rubric)



    def test_skill_requires_kinetic_negative_space(self):
        skill = self.read("SKILL.md")
        self.assertIn("kinetic negative space", skill)
        self.assertIn("35–55%", skill)

    def test_prompt_recipe_rejects_blank_static_space(self):
        recipes = self.read("references/prompt-recipes.md")
        self.assertIn("Negative space must not be blank or static", recipes)
        self.assertIn("前景掠影", recipes)
        self.assertIn("中景拖影", recipes)

    def test_quality_rubric_requires_motion_layers(self):
        rubric = self.read("references/quality-rubric.md")
        self.assertIn("Kinetic Atmosphere", rubric)
        self.assertIn("static empty background", rubric)
if __name__ == "__main__":
    unittest.main()
