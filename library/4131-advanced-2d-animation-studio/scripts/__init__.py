"""
Advanced 2D Animation Studio - Main Package
"""

__version__ = "1.0.0"
__author__ = "JARVIS"

from .animation_studio import AnimationStudio
from .scene import Scene
from .character import Character
from .camera import Camera
from .project import AnimationProject
from .renderer import VideoRenderer
from .templates import TemplateManager
from .audio import AudioManager

__all__ = [
    "AnimationStudio",
    "Scene",
    "Character",
    "Camera",
    "AnimationProject",
    "VideoRenderer",
    "TemplateManager",
    "AudioManager",
]