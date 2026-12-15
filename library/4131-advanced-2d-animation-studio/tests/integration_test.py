"""
Advanced 2D Animation Studio - Integration Tests
"""

import sys
import tempfile
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.animation_studio import AnimationStudio
from scripts.project import AnimationProject
from scripts.scene import Scene
from scripts.character import create_professor_rig


class TestIntegration:
    """Integration tests for the full pipeline."""

    def setup_method(self):
        """Set up test fixtures."""
        self.studio = AnimationStudio()
        self.temp_dir = Path(tempfile.mkdtemp())

    def teardown_method(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_full_pipeline_explainer(self):
        """Test creating and rendering an explainer video."""
        # Create project from template
        project = self.studio.new_project(
            template="explainer-whiteboard",
            title="Test Explainer",
            duration=15
        )

        # Verify project has scenes from template
        assert len(project.scenes) == 3
        assert project.title == "Test Explainer"

        # Add a simple custom scene
        custom_scene = Scene("Custom", duration=5)
        custom_scene.add_text("Custom Content", position=[960, 540], size=48)
        project.add_scene(custom_scene)

        # Validate project
        issues = project.validate()
        # Should only have warnings, no critical errors
        critical = [i for i in issues if "error" in i.lower() or "invalid duration" in i.lower()]
        assert len(critical) == 0

        # Test serialization
        json_str = project.to_json()
        project2 = AnimationProject.from_json(json_str, studio=self.studio)
        assert project2.title == project.title
        assert len(project2.scenes) == len(project.scenes)

    def test_full_pipeline_social(self):
        """Test creating a social media video."""
        project = self.studio.new_project(
            template="social-tiktok",
            title="TikTok Test",
            duration=30
        )

        assert len(project.scenes) == 3
        assert project.settings.resolution == [1080, 1920]
        assert project.export_config.get("profile") == "tiktok"

    def test_character_animation_workflow(self):
        """Test character animation workflow."""
        rig = create_professor_rig()

        from scripts.character import Character
        char = Character(rig)

        # Play animation
        char.play_animation("idle", loop=True)
        assert char.current_animation == "idle"

        # Update animation
        char.update_animation(0.5)
        assert char.animation_time > 0

        # Set expression
        char.set_expression("happy")
        assert char.current_expression == "happy"

        # Lip sync
        queue = char.animate_lip_sync("Hello world")
        assert len(queue) > 0

        # Get bone transforms
        transform = char.get_bone_transform("head")
        assert "position" in transform
        assert "angle" in transform

    def test_scene_layer_timing(self):
        """Test scene layer timing and visibility."""
        scene = Scene("Timing Test", duration=10)

        # Add layers with different timing
        scene.add_text("Early", start_time=0, duration=3)
        scene.add_text("Middle", start_time=3, duration=4)
        scene.add_text("Late", start_time=7, duration=3)

        # Check layers at different times
        early = scene.get_layers_at_time(1.0)
        assert len(early) == 1
        assert early[0].properties["content"] == "Early"

        middle = scene.get_layers_at_time(5.0)
        assert len(middle) == 1
        assert middle[0].properties["content"] == "Middle"

        late = scene.get_layers_at_time(8.0)
        assert len(late) == 1
        assert late[0].properties["content"] == "Late"

        # Overlap period
        overlap = scene.get_layers_at_time(3.5)
        assert len(overlap) == 2

    def test_transition_handling(self):
        """Test scene transitions."""
        project = AnimationProject(title="Transition Test", studio=self.studio)

        scene1 = Scene("Scene 1", duration=5)
        scene2 = Scene("Scene 2", duration=5)
        scene3 = Scene("Scene 3", duration=5)

        project.add_scene(scene1)
        project.add_scene(scene2)
        project.add_scene(scene3)

        project.add_transition(scene1.id, scene2.id, "crossfade", duration=1.0)
        project.add_transition(scene2.id, scene3.id, "wipe", duration=0.5)

        assert len(project.transitions) == 2

        # Verify transition data
        t1 = project.transitions[f"{scene1.id}->{scene2.id}"]
        assert t1["type"] == "crossfade"
        assert t1["duration"] == 1.0

    def test_export_profiles(self):
        """Test export profile configurations."""
        profiles = [
            "youtube-1080p", "youtube-4k", "youtube-720p",
            "tiktok", "instagram-reel", "instagram-square",
            "linkedin", "presentation", "twitter"
        ]

        for profile_name in profiles:
            profile = self.studio.get_export_profile(profile_name)
            assert profile is not None, f"Profile {profile_name} not found"
            assert "width" in profile
            assert "height" in profile
            assert "fps" in profile
            assert "codec" in profile

    def test_color_palettes(self):
        """Test color palette availability."""
        palettes = self.studio.list_styles()
        expected = ["vibrant", "professional", "minimalist", "dark-tech", "warm", "pastel"]

        for palette in expected:
            assert palette in palettes, f"Palette {palette} not found"

        # Verify palette structure
        for palette_name in palettes:
            palette = self.studio.config.color_palettes[palette_name]
            assert "primary" in palette
            assert "secondary" in palette
            assert "accent" in palette
            assert "background" in palette
            assert "text" in palette
            assert "highlight" in palette

    def test_animation_presets(self):
        """Test animation presets."""
        presets = self.studio.config.animation_presets
        expected = ["fade-in", "fade-out", "slide-up", "slide-down",
                    "zoom-in", "typewriter", "draw", "bounce", "shake", "pulse"]

        for preset in expected:
            assert preset in presets, f"Animation preset {preset} not found"

    def test_transition_presets(self):
        """Test transition presets."""
        transitions = self.studio.config.transitions
        expected = ["crossfade", "fade-to-black", "fade-to-white",
                    "wipe-left", "wipe-right", "wipe-up", "wipe-down",
                    "slide-left", "slide-right", "zoom-blur", "glitch", "morph"]

        for trans in expected:
            assert trans in transitions, f"Transition {trans} not found"

    def test_batch_render_simulation(self):
        """Test batch render setup (without actual rendering)."""
        # Create multiple projects
        projects = []
        for i in range(3):
            project = self.studio.new_project(
                title=f"Batch Project {i}",
                duration=10
            )
            project.add_scene(Scene(f"Scene {i}", duration=10))
            projects.append(project)

        # Simulate batch render (just verify setup)
        assert len(projects) == 3
        for p in projects:
            assert p.title.startswith("Batch Project")

    def test_template_customization(self):
        """Test customizing template after applying."""
        project = self.studio.new_project(
            template="explainer-whiteboard",
            title="Customized",
            duration=20
        )

        # Override settings
        project.settings.background_color = "#000000"
        project.settings.color_palette = "dark-tech"
        project.settings.fps = 60

        assert project.settings.background_color == "#000000"
        assert project.settings.color_palette == "dark-tech"
        assert project.settings.fps == 60

        # Modify a scene
        if project.scenes:
            scene = project.scenes[0]
            scene.background_color = "#111111"
            scene.add_text("New Text", position=[100, 100])

            assert scene.background_color == "#111111"
            assert len(scene.layers) > 0


class TestErrorHandling:
    """Test error handling and edge cases."""

    def setup_method(self):
        """Set up test fixtures."""
        self.studio = AnimationStudio()

    def test_invalid_template(self):
        """Test applying invalid template raises error."""
        project = AnimationProject(title="Test", studio=self.studio)
        with pytest.raises(ValueError):
            project.apply_template("nonexistent-template", self.studio.template_manager)

    def test_invalid_export_profile(self):
        """Test invalid export profile."""
        profile = self.studio.get_export_profile("nonexistent")
        assert profile is None

    def test_empty_project_render(self):
        """Test rendering empty project."""
        project = AnimationProject(title="Empty", studio=self.studio)
        issues = project.validate()
        assert len(issues) > 0

    def test_scene_duration_zero(self):
        """Test scene with zero duration."""
        scene = Scene("Zero", duration=0)
        project = AnimationProject(title="Test", studio=self.studio)
        project.add_scene(scene)

        issues = project.validate()
        assert any("invalid duration" in issue.lower() for issue in issues)

    def test_character_invalid_animation(self):
        """Test character with invalid animation."""
        from scripts.character import create_professor_rig, Character
        rig = create_professor_rig()
        char = Character(rig)

        with pytest.raises(ValueError):
            char.play_animation("nonexistent")

    def test_character_invalid_expression(self):
        """Test character with invalid expression."""
        from scripts.character import create_professor_rig, Character
        rig = create_professor_rig()
        char = Character(rig)

        with pytest.raises(ValueError):
            char.set_expression("nonexistent")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])