"""
Advanced 2D Animation Studio - Project Tests
"""

import sys
import json
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.project import AnimationProject, ProjectSettings
from scripts.scene import Scene
from scripts.animation_studio import AnimationStudio


class TestAnimationProject:
    """Test AnimationProject functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.studio = AnimationStudio()
        self.project = AnimationProject(
            title="Test Project",
            duration=30.0,
            studio=self.studio
        )

    def test_project_creation(self):
        """Test basic project creation."""
        assert self.project.title == "Test Project"
        assert self.project.duration == 30.0
        assert self.project.id is not None
        assert len(self.project.scenes) == 0

    def test_project_with_settings(self):
        """Test project with custom settings."""
        project = AnimationProject(
            title="Custom",
            duration=60,
            settings={
                "resolution": [1280, 720],
                "fps": 24,
                "background_color": "#ffffff",
                "color_palette": "minimalist"
            }
        )
        assert project.settings.resolution == [1280, 720]
        assert project.settings.fps == 24
        assert project.settings.background_color == "#ffffff"
        assert project.settings.color_palette == "minimalist"

    def test_add_scene(self):
        """Test adding scenes."""
        scene1 = Scene("Scene 1", duration=10)
        scene2 = Scene("Scene 2", duration=15)
        scene3 = Scene("Scene 3", duration=5)

        self.project.add_scene(scene1)
        self.project.add_scene(scene2)
        self.project.add_scene(scene3)

        assert len(self.project.scenes) == 3
        # Duration should update to sum of scenes
        assert self.project.duration >= 30

    def test_remove_scene(self):
        """Test removing scene."""
        scene1 = Scene("Scene 1", duration=10)
        scene2 = Scene("Scene 2", duration=10)

        self.project.add_scene(scene1)
        self.project.add_scene(scene2)

        scene1_id = scene1.id
        scene2_id = scene2.id

        # Remove first scene
        result = self.project.remove_scene(scene1_id)
        assert result is True
        assert len(self.project.scenes) == 1
        assert self.project.scenes[0].id == scene2_id

        # Remove non-existent
        result = self.project.remove_scene("invalid")
        assert result is False

    def test_get_scene(self):
        """Test getting scene by ID."""
        scene = Scene("Target Scene", duration=10)
        self.project.add_scene(scene)

        found = self.project.get_scene(scene.id)
        assert found is not None
        assert found.name == "Target Scene"

        not_found = self.project.get_scene("invalid")
        assert not_found is None

    def test_reorder_scenes(self):
        """Test reordering scenes."""
        scenes = [Scene(f"Scene {i}", duration=5) for i in range(3)]
        for s in scenes:
            self.project.add_scene(s)

        ids = [s.id for s in scenes]
        # Reverse order
        self.project.reorder_scenes(list(reversed(ids)))

        assert self.project.scenes[0].name == "Scene 2"
        assert self.project.scenes[1].name == "Scene 1"
        assert self.project.scenes[2].name == "Scene 0"

    def test_add_transition(self):
        """Test adding transitions between scenes."""
        scene1 = Scene("Scene 1", duration=5)
        scene2 = Scene("Scene 2", duration=5)
        scene3 = Scene("Scene 3", duration=5)

        self.project.add_scene(scene1)
        self.project.add_scene(scene2)
        self.project.add_scene(scene3)

        self.project.add_transition(scene1.id, scene2.id, "crossfade", duration=1.5)
        self.project.add_transition(scene2.id, scene3.id, "wipe", duration=0.5, direction="left")

        assert len(self.project.transitions) == 2
        key1 = f"{scene1.id}->{scene2.id}"
        key2 = f"{scene2.id}->{scene3.id}"
        assert key1 in self.project.transitions
        assert key2 in self.project.transitions
        assert self.project.transitions[key1]["type"] == "crossfade"
        assert self.project.transitions[key1]["duration"] == 1.5
        assert self.project.transitions[key2]["direction"] == "left"

    def test_set_export(self):
        """Test setting export configuration."""
        self.project.set_export("youtube-1080p", "output.mp4", quality="high")

        assert self.project.export_config["profile"] == "youtube-1080p"
        assert self.project.export_config["output_path"] == "output.mp4"
        assert self.project.export_config["quality"] == "high"

    def test_get_total_duration(self):
        """Test total duration calculation."""
        self.project.add_scene(Scene("S1", duration=10))
        self.project.add_scene(Scene("S2", duration=15))
        self.project.add_scene(Scene("S3", duration=5))

        assert self.project.get_total_duration() == 30

    def test_validate_empty_project(self):
        """Test validation of empty project."""
        empty_project = AnimationProject(title="Empty")
        issues = empty_project.validate()
        assert len(issues) > 0
        assert any("No scenes" in issue for issue in issues)

    def test_validate_invalid_duration(self):
        """Test validation with invalid duration."""
        project = AnimationProject(title="Test", duration=-5)
        issues = project.validate()
        assert any("Invalid project duration" in issue for issue in issues)

    def test_validate_layer_timing(self):
        """Test validation catches layer timing issues."""
        project = AnimationProject(title="Test", duration=5)
        scene = Scene("Test Scene", duration=5)

        # Layer starts after scene ends
        scene.add_text("Late", start_time=10, duration=2)
        project.add_scene(scene)

        issues = project.validate()
        assert any("starts after scene ends" in issue for issue in issues)

    def test_project_serialization(self):
        """Test project to_json and from_json."""
        self.project.add_scene(Scene("Scene 1", duration=10))
        self.project.add_scene(Scene("Scene 2", duration=10))
        self.project.add_transition(
            self.project.scenes[0].id,
            self.project.scenes[1].id,
            "crossfade"
        )
        self.project.set_export("youtube-1080p", "out.mp4")

        json_str = self.project.to_json()
        assert "Test Project" in json_str
        assert "Scene 1" in json_str
        assert "crossfade" in json_str
        assert "youtube-1080p" in json_str

        # Deserialize
        project2 = AnimationProject.from_json(json_str, studio=self.studio)
        assert project2.title == "Test Project"
        assert len(project2.scenes) == 2
        assert len(project2.transitions) == 1
        assert project2.export_config["profile"] == "youtube-1080p"

    def test_project_to_dict(self):
        """Test project to_dict."""
        data = self.project.to_dict()

        assert data["id"] == self.project.id
        assert data["title"] == "Test Project"
        assert data["duration"] == 30.0
        assert "settings" in data
        assert "scenes" in data
        assert "transitions" in data
        assert "export" in data
        assert "metadata" in data

    def test_save_load_file(self, tmp_path):
        """Test saving and loading project from file."""
        self.project.add_scene(Scene("Test Scene", duration=10))
        self.project.metadata["author"] = "Test Author"

        file_path = tmp_path / "test_project.json"
        self.project.save(str(file_path))

        assert file_path.exists()

        loaded = AnimationProject.load(str(file_path), studio=self.studio)
        assert loaded.title == "Test Project"
        assert loaded.metadata["author"] == "Test Author"
        assert len(loaded.scenes) == 1


class TestProjectSettings:
    """Test ProjectSettings dataclass."""

    def test_default_settings(self):
        """Test default settings."""
        settings = ProjectSettings()
        assert settings.resolution == [1920, 1080]
        assert settings.fps == 30
        assert settings.background_color == "#1a1a2e"
        assert settings.global_audio is None
        assert settings.color_palette == "vibrant"
        assert settings.quality == "high"

    def test_custom_settings(self):
        """Test custom settings."""
        settings = ProjectSettings(
            resolution=[1280, 720],
            fps=24,
            background_color="#000000",
            color_palette="dark-tech",
            quality="ultra"
        )
        assert settings.resolution == [1280, 720]
        assert settings.fps == 24
        assert settings.background_color == "#000000"
        assert settings.color_palette == "dark-tech"
        assert settings.quality == "ultra"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])