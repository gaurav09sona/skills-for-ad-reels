"""
Advanced 2D Animation Studio - Template Tests
"""

import sys
import json
import tempfile
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.templates import TemplateManager
from scripts.animation_studio import AnimationStudio


class TestTemplateManager:
    """Test TemplateManager functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.studio = AnimationStudio()
        self.config = self.studio.config
        self.manager = TemplateManager(self.temp_dir / "templates", self.config)

    def teardown_method(self):
        """Clean up temp directory."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_default_templates_created(self):
        """Test that default templates are created on init."""
        templates = self.manager.list_templates()

        # Should have templates from all categories
        categories = set(t["category"] for t in templates)
        assert "explainer" in categories
        assert "social" in categories
        assert "product-demo" in categories
        assert "titles" in categories

        # Check specific templates exist
        template_ids = [t["id"] for t in templates]
        assert "whiteboard" in template_ids
        assert "character-driven" in template_ids
        assert "tiktok" in template_ids
        assert "cinematic-glitch" in template_ids

    def test_list_templates(self):
        """Test listing templates returns correct metadata."""
        templates = self.manager.list_templates()

        for t in templates:
            assert "id" in t
            assert "name" in t
            assert "description" in t
            assert "category" in t
            assert "scene_count" in t
            assert "duration" in t

    def test_get_template(self):
        """Test getting a specific template."""
        template = self.manager.get_template("whiteboard")
        assert template is not None
        assert template["id"] == "whiteboard"
        assert template["name"] == "Whiteboard Explainer"
        assert template["category"] == "explainer"
        assert len(template["scenes"]) == 3

    def test_get_nonexistent_template(self):
        """Test getting non-existent template returns None."""
        template = self.manager.get_template("nonexistent")
        assert template is None

    def test_template_structure(self):
        """Test template has required structure."""
        template = self.manager.get_template("tiktok")
        assert template is not None

        # Check required fields
        assert "name" in template
        assert "description" in template
        assert "category" in template
        assert "settings" in template
        assert "scenes" in template

        # Check settings
        settings = template["settings"]
        assert "resolution" in settings
        assert "fps" in settings
        assert "background_color" in settings
        assert "color_palette" in settings

        # Check scenes
        for scene in template["scenes"]:
            assert "name" in scene
            assert "duration" in scene
            assert "layers" in scene

    def test_save_template(self):
        """Test saving a custom template."""
        custom_template = {
            "id": "custom-test",
            "name": "Custom Test Template",
            "description": "A test template",
            "category": "explainer",
            "settings": {
                "resolution": [1920, 1080],
                "fps": 30,
                "background_color": "#000000",
                "color_palette": "vibrant"
            },
            "scenes": [
                {
                    "name": "Test Scene",
                    "duration": 5,
                    "layers": [
                        {"type": "text", "content": "Test", "position": [960, 540]}
                    ]
                }
            ]
        }

        result = self.manager.save_template("custom-test", "explainer", custom_template)
        assert result is True

        # Verify it can be retrieved
        loaded = self.manager.get_template("custom-test")
        assert loaded is not None
        assert loaded["name"] == "Custom Test Template"

    def test_save_template_invalid_category(self):
        """Test saving template creates category directory."""
        custom_template = {
            "id": "new-cat-template",
            "name": "New Category Template",
            "category": "new-category",
            "settings": {"resolution": [1920, 1080], "fps": 30},
            "scenes": []
        }

        result = self.manager.save_template("new-cat-template", "new-category", custom_template)
        assert result is True

        # Category directory should be created
        loaded = self.manager.get_template("new-cat-template")
        assert loaded is not None

    def test_explainer_templates(self):
        """Test explainer category templates."""
        explainer_templates = [
            t for t in self.manager.list_templates()
            if t["category"] == "explainer"
        ]

        assert len(explainer_templates) >= 3

        # Check whiteboard template
        wb = self.manager.get_template("whiteboard")
        assert wb["settings"]["background_color"] == "#ffffff"
        assert wb["settings"]["color_palette"] == "minimalist"
        assert len(wb["scenes"]) == 3
        assert "transitions" in wb

    def test_social_templates(self):
        """Test social media templates."""
        social_templates = [
            t for t in self.manager.list_templates()
            if t["category"] == "social"
        ]

        assert len(social_templates) >= 3

        # Check tiktok template
        tiktok = self.manager.get_template("tiktok")
        assert tiktok["platform"] == "tiktok"
        assert tiktok["export_profile"] == "tiktok"
        assert tiktok["settings"]["resolution"] == [1080, 1920]  # Vertical

        # Check instagram-reel
        reel = self.manager.get_template("instagram-reel")
        assert reel["platform"] == "instagram"
        assert reel["export_profile"] == "instagram-reel"

    def test_title_templates(self):
        """Test title sequence templates."""
        title_templates = [
            t for t in self.manager.list_templates()
            if t["category"] == "titles"
        ]

        assert len(title_templates) >= 2

        # Check cinematic-glitch
        glitch = self.manager.get_template("cinematic-glitch")
        assert glitch["settings"]["background_color"] == "#000000"
        assert glitch["settings"]["color_palette"] == "dark-tech"

    def test_product_demo_templates(self):
        """Test product demo templates."""
        demo_templates = [
            t for t in self.manager.list_templates()
            if t["category"] == "product-demo"
        ]

        assert len(demo_templates) >= 1

        tech = self.manager.get_template("tech-product")
        assert tech["export_profile"] == "youtube-1080p"
        assert tech["settings"]["color_palette"] == "dark-tech"


class TestTemplateIntegration:
    """Test template integration with AnimationStudio."""

    def setup_method(self):
        """Set up test fixtures."""
        self.studio = AnimationStudio()

    def test_apply_template_to_project(self):
        """Test applying template creates project with scenes."""
        from scripts.project import AnimationProject

        project = AnimationProject(title="From Template", duration=60, studio=self.studio)
        project.apply_template("whiteboard", self.studio.template_manager)

        assert len(project.scenes) == 3
        assert project.settings.background_color == "#ffffff"
        assert project.settings.color_palette == "minimalist"
        assert len(project.transitions) == 2

    def test_apply_social_template(self):
        """Test applying social media template."""
        from scripts.project import AnimationProject

        project = AnimationProject(title="TikTok Video", duration=30, studio=self.studio)
        project.apply_template("tiktok", self.studio.template_manager)

        assert len(project.scenes) == 3
        assert project.settings.resolution == [1080, 1920]
        assert project.export_config.get("profile") == "tiktok"

    def test_apply_nonexistent_template(self):
        """Test applying non-existent template raises error."""
        from scripts.project import AnimationProject

        project = AnimationProject(title="Test", studio=self.studio)
        with pytest.raises(ValueError):
            project.apply_template("nonexistent", self.studio.template_manager)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])