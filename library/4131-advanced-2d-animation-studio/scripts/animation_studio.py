"""
Advanced 2D Animation Studio - Core Studio Class
"""

import os
import yaml
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

from .scene import Scene
from .character import Character
from .project import AnimationProject
from .renderer import VideoRenderer
from .templates import TemplateManager
from .audio import AudioManager


@dataclass
class StudioConfig:
    """Studio configuration loaded from config.yaml"""
    defaults: Dict[str, Any] = field(default_factory=dict)
    characters: Dict[str, Any] = field(default_factory=dict)
    templates: Dict[str, Any] = field(default_factory=dict)
    audio: Dict[str, Any] = field(default_factory=dict)
    export_profiles: Dict[str, Any] = field(default_factory=dict)
    color_palettes: Dict[str, Any] = field(default_factory=dict)
    animation_presets: Dict[str, Any] = field(default_factory=dict)
    transitions: Dict[str, Any] = field(default_factory=dict)
    quality_presets: Dict[str, Any] = field(default_factory=dict)
    batch: Dict[str, Any] = field(default_factory=dict)


class AnimationStudio:
    """
    Main entry point for the Advanced 2D Animation Studio.
    Manages projects, templates, characters, and rendering.
    """

    def __init__(self, config_path: Optional[str] = None, base_path: Optional[str] = None):
        """
        Initialize the animation studio.

        Args:
            config_path: Path to config.yaml file
            base_path: Base directory for the skill (assets, templates, etc.)
        """
        self.base_path = Path(base_path) if base_path else Path(__file__).parent.parent
        self.config = self._load_config(config_path)
        self.template_manager = TemplateManager(self.base_path / "templates", self.config)
        self.audio_manager = AudioManager(self.config.audio)
        self.renderer = VideoRenderer(self.config)
        self._projects: Dict[str, AnimationProject] = {}

    def _load_config(self, config_path: Optional[str]) -> StudioConfig:
        """Load configuration from YAML file."""
        config = StudioConfig()

        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                data = yaml.safe_load(f)
        else:
            # Try default locations
            default_paths = [
                self.base_path / "config" / "config.yaml",
                Path(__file__).parent.parent / "config" / "config.yaml",
            ]
            data = {}
            for path in default_paths:
                if path.exists():
                    with open(path, 'r') as f:
                        data = yaml.safe_load(f)
                    break

        if data:
            config.defaults = data.get('defaults', {})
            config.characters = data.get('characters', {})
            config.templates = data.get('templates', {})
            config.audio = data.get('audio', {})
            config.export_profiles = data.get('export_profiles', {})
            config.color_palettes = data.get('color_palettes', {})
            config.animation_presets = data.get('animation_presets', {})
            config.transitions = data.get('transitions', {})
            config.quality_presets = data.get('quality_presets', {})
            config.batch = data.get('batch', {})

        return config

    def new_project(
        self,
        template: Optional[str] = None,
        title: str = "Untitled Animation",
        duration: float = 60.0,
        settings: Optional[Dict[str, Any]] = None
    ) -> AnimationProject:
        """
        Create a new animation project.

        Args:
            template: Template name to use (optional)
            title: Project title
            duration: Total duration in seconds
            settings: Override default settings

        Returns:
            AnimationProject instance
        """
        project = AnimationProject(
            title=title,
            duration=duration,
            settings={**self.config.defaults, **(settings or {})},
            studio=self
        )

        if template:
            project.apply_template(template, self.template_manager)

        self._projects[project.id] = project
        return project

    def load_project(self, project_path: str) -> AnimationProject:
        """Load a project from a JSON file."""
        project = AnimationProject.load(project_path, studio=self)
        self._projects[project.id] = project
        return project

    def get_project(self, project_id: str) -> Optional[AnimationProject]:
        """Get a project by ID."""
        return self._projects.get(project_id)

    def list_templates(self) -> List[Dict[str, Any]]:
        """List all available templates with metadata."""
        return self.template_manager.list_templates()

    def list_characters(self) -> List[Dict[str, Any]]:
        """List all available character rigs."""
        chars_path = self.base_path / "assets" / "characters"
        characters = []

        if chars_path.exists():
            for char_dir in chars_path.iterdir():
                if char_dir.is_dir():
                    rig_file = char_dir / "rig.json"
                    if rig_file.exists():
                        with open(rig_file, 'r') as f:
                            rig_data = json.load(f)
                        characters.append({
                            'id': char_dir.name,
                            'name': rig_data.get('name', char_dir.name),
                            'description': rig_data.get('description', ''),
                            'animations': list((char_dir / 'animations').glob('*.json')) if (char_dir / 'animations').exists() else []
                        })

        return characters

    def list_styles(self) -> List[str]:
        """List available color palette styles."""
        return list(self.config.color_palettes.keys())

    def get_export_profile(self, profile_name: str) -> Optional[Dict[str, Any]]:
        """Get export profile configuration."""
        return self.config.export_profiles.get(profile_name)

    def render_project(
        self,
        project: AnimationProject,
        output_path: str,
        profile: str = "youtube-1080p",
        quality: str = "high",
        progress_callback: Optional[callable] = None
    ) -> bool:
        """
        Render a project to video file.

        Args:
            project: AnimationProject to render
            output_path: Output file path
            profile: Export profile name
            quality: Quality preset (draft, preview, high, ultra)
            progress_callback: Optional callback for progress updates

        Returns:
            True if successful, False otherwise
        """
        export_config = self.get_export_profile(profile)
        if not export_config:
            raise ValueError(f"Unknown export profile: {profile}")

        quality_config = self.config.quality_presets.get(quality, self.config.quality_presets['high'])

        return self.renderer.render(
            project=project,
            output_path=output_path,
            export_config=export_config,
            quality_config=quality_config,
            progress_callback=progress_callback
        )

    def batch_render(
        self,
        projects: List[AnimationProject],
        output_dir: str,
        profile: str = "youtube-1080p",
        max_parallel: int = 2
    ) -> Dict[str, bool]:
        """
        Render multiple projects in batch.

        Args:
            projects: List of projects to render
            output_dir: Output directory
            profile: Export profile
            max_parallel: Maximum parallel renders

        Returns:
            Dictionary mapping project ID to success status
        """
        results = {}
        import concurrent.futures

        with concurrent.futures.ThreadPoolExecutor(max_workers=max_parallel) as executor:
            futures = {}
            for project in projects:
                output_path = Path(output_dir) / f"{project.title.replace(' ', '_')}.mp4"
                future = executor.submit(self.render_project, project, str(output_path), profile)
                futures[future] = project.id

            for future in concurrent.futures.as_completed(futures):
                project_id = futures[future]
                try:
                    results[project_id] = future.result()
                except Exception as e:
                    print(f"Error rendering {project_id}: {e}")
                    results[project_id] = False

        return results

    def preview_template(self, template_name: str) -> Dict[str, Any]:
        """Get a preview of a template configuration."""
        return self.template_manager.get_template(template_name)

    def create_character(self, character_id: str) -> Optional[Character]:
        """Load a character rig by ID."""
        char_path = self.base_path / "assets" / "characters" / character_id
        if char_path.exists():
            return Character.load(char_path)
        return None