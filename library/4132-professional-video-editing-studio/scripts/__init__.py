"""
Professional Video Editing Studio - Main Package
"""

__version__ = "1.0.0"
__author__ = "JARVIS"

from .video_editor import VideoEditor
from .composition import Composition
from .effects import EffectsProcessor
from .transitions import TransitionLibrary
from .audio_sync import AudioSynchronizer
from .stabilize import Stabilizer
from .chroma_key import ChromaKeyer
from .captions import CaptionGenerator

__all__ = [
    "VideoEditor",
    "Composition",
    "EffectsProcessor",
    "TransitionLibrary",
    "AudioSynchronizer",
    "Stabilizer",
    "ChromaKeyer",
    "CaptionGenerator",
]