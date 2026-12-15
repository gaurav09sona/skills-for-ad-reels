"""
Advanced 2D Animation Studio - Project Module
"""

import json
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path

from .scene import Scene
from .animation_studio import AnimationStudio


@dataclass
class ProjectSettings:
    """Project-level settings."""
    resolution: List[int] = field(default_factory=lambda: [1920, 1080])
    fps: int = 30
    background_color: str = "#1a1a2e"
    global_audio: Optional[str] = None
    color_palette: str = "vibrant"
    quality: str = "high"


class AnimationProject:
    """
    An animation project containing scenes, settings, and export configuration.
    """

    def __init__(
        self,
        title: str = "Untitled Animation",
        duration: float = 60.0,
        settings: Optional[Dict[str, Any]] = None,
        studio: Optional[AnimationStudio] = None
    ):
        self.id = str(uuid.uuid4())[:8]
        self.title = title
        self.duration = duration
        self.settings = ProjectSettings(**(settings or {}))
        self.studio = studio
        self.scenes: List[Scene] = []
        self.transitions: Dict[str, Dict[str, Any]] = {}  # scene_id -> transition config
        self.export_config: Dict[str, Any] = {}
        self.metadata: Dict[str, Any] = {
            "created": "",
            "modified": "",
            "version": "1.0",
            "author": ""
        }

    def add_scene(self, scene: Scene):
        """Add a scene to the project."""
        self.scenes.append(scene)
        # Update project duration if needed
        scene_end = sum(s.duration for s in self.scenes)
        if scene_end > self.duration:
            self.duration = scene_end

    def remove_scene(self, scene_id: str) -> bool:
        """Remove a scene by ID."""
        for i, scene in enumerate(self.scenes):
            if scene.id == scene_id:
                self.scenes.pop(i)
                return True
        return False

    def get_scene(self, scene_id: str) -> Optional[Scene]:
        """Get a scene by ID."""
        for scene in self.scenes:
            if scene.id == scene_id:
                return scene
        return None

    def reorder_scenes(self, scene_ids: List[str]):
        """Reorder scenes by ID list."""
        scene_map = {s.id: s for s in self.scenes}
        self.scenes = [scene_map[sid] for sid in scene_ids if sid in scene_map]

    def add_transition(self, from_scene_id: str, to_scene_id: str, transition_type: str, duration: float = 1.0, **params):
        """Add a transition between two scenes."""
        self.transitions[f"{from_scene_id}->{to_scene_id}"] = {
            "from": from_scene_id,
            "to": to_scene_id,
            "type": transition_type,
            "duration": duration,
            **params
        }

    def apply_template(self, template_name: str, template_manager):
        """Apply a template to the project."""
        template = template_manager.get_template(template_name)
        if not template:
            raise ValueError(f"Template '{template_name}' not found")

        # Apply template settings
        if "settings" in template:
            for key, value in template["settings"].items():
                if hasattr(self.settings, key):
                    setattr(self.settings, key, value)

        # Create scenes from template
        for scene_template in template.get("scenes", []):
            scene = Scene.from_dict(scene_template)
            self.add_scene(scene)

        # Apply transitions from template
        for trans in template.get("transitions", []):
            self.add_transition(
                trans["from"],
                trans["to"],
                trans["type"],
                trans.get("duration", 1.0)
            )

    def set_export(self, profile: str, output_path: str, **overrides):
        """Set export configuration."""
        self.export_config = {
            "profile": profile,
            "output_path": output_path,
            **overrides
        }

    def get_total_duration(self) -> float:
        """Calculate total duration of all scenes."""
        return sum(scene.get_total_duration() for scene in self.scenes)

    def validate(self) -> List[str]:
        """Validate project and return list of warnings/errors."""
        issues = []

        if not self.scenes:
            issues.append("No scenes in project")

        if self.duration <= 0:
            issues.append("Invalid project duration")

        for i, scene in enumerate(self.scenes):
            if scene.duration <= 0:
                issues.append(f"Scene {i} ({scene.name}) has invalid duration")

            # Check for layers extending beyond scene duration
            for layer in scene.layers:
                if layer.start_time >= scene.duration:
                    issues.append(f"Layer '{layer.name}' in scene '{scene.name}' starts after scene ends")
                if layer.end_time and layer.end_time > scene.duration:
                    issues.append(f"Layer '{layer.name}' in scene '{scene.name}' ends after scene ends")

        return issues

    def to_dict(self) -> Dict[str, Any]:
        """Serialize project to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "duration": self.duration,
            "settings": {
                "resolution": self.settings.resolution,
                "fps": self.settings.fps,
                "background_color": self.settings.background_color,
                "global_audio": self.settings.global_audio,
                "color_palette": self.settings.color_palette,
                "quality": self.settings.quality
            },
            "scenes": [scene.to_dict() for scene in self.scenes],
            "transitions": self.transitions,
            "export": self.export_config,
            "metadata": self.metadata
        }

    def to_json(self, indent: int = 2) -> str:
        """Serialize project to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)

    def save(self, path: str):
        """Save project to JSON file."""
        with open(path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: str, studio: AnimationStudio = None) -> 'AnimationProject':
        """Load project from JSON file."""
        with open(path, 'r') as f:
            data = json.load(f)

        project = cls(
            title=data.get("title", "Untitled"),
            duration=data.get("duration", 60.0),
            settings=data.get("settings", {}),
            studio=studio
        )
        project.id = data.get("id", project.id)
        project.metadata = data.get("metadata", project.metadata)
        project.transitions = data.get("transitions", {})
        project.export_config = data.get("export", {})

        for scene_data in data.get("scenes", []):
            scene = Scene.from_dict(scene_data)
            project.add_scene(scene)

        return project

    @classmethod
    def from_json(cls, json_str: str, studio: AnimationStudio = None) -> 'AnimationProject':
        """Load project from JSON string."""
        data = json.loads(json_str)
        return cls.load_from_dict(data, studio)

    @classmethod
    def load_from_dict(cls, data: Dict[str, Any], studio: AnimationStudio = None) -> 'AnimationProject':
        """Load project from dictionary."""
        project = cls(
            title=data.get("title", "Untitled"),
            duration=data.get("duration", 60.0),
            settings=data.get("settings", {}),
            studio=studio
        )
        project.id = data.get("id", project.id)
        project.metadata = data.get("metadata", project.metadata)
        project.transitions = data.get("transitions", {})
        project.export_config = data.get("export", {})

        for scene_data in data.get("scenes", []):
            scene = Scene.from_dict(scene_data)
            project.add_scene(scene)

        return project