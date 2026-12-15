"""
Advanced 2D Animation Studio - Scene Module
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
import uuid


class LayerType(Enum):
    BACKGROUND = "background"
    CHARACTER = "character"
    TEXT = "text"
    IMAGE = "image"
    SHAPE = "shape"
    VIDEO = "video"
    PARTICLE = "particle"
    DRAWING = "drawing"


class AnimationType(Enum):
    FADE_IN = "fade-in"
    FADE_OUT = "fade-out"
    SLIDE_UP = "slide-up"
    SLIDE_DOWN = "slide-down"
    ZOOM_IN = "zoom-in"
    ZOOM_OUT = "zoom-out"
    TYPEWRITER = "typewriter"
    DRAW = "draw"
    BOUNCE = "bounce"
    SHAKE = "shake"
    PULSE = "pulse"
    ROTATE = "rotate"
    CUSTOM = "custom"


@dataclass
class Animation:
    """Represents an animation applied to a layer."""
    type: AnimationType
    start_time: float = 0.0
    duration: float = 1.0
    easing: str = "ease-in-out"
    parameters: Dict[str, Any] = field(default_factory=dict)
    keyframes: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class Layer:
    """A single layer in a scene."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    type: LayerType = LayerType.IMAGE
    name: str = ""
    asset: Optional[str] = None
    position: List[float] = field(default_factory=lambda: [0.0, 0.0])
    scale: float = 1.0
    rotation: float = 0.0
    opacity: float = 1.0
    visible: bool = True
    z_index: int = 0
    animation: Optional[Animation] = None
    start_time: float = 0.0
    end_time: Optional[float] = None
    properties: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.end_time is None:
            self.end_time = float('inf')


@dataclass
class Camera:
    """Camera settings for a scene."""
    position: List[float] = field(default_factory=lambda: [960.0, 540.0])
    zoom: float = 1.0
    rotation: float = 0.0
    animation: Optional[Animation] = None
    target: Optional[List[float]] = None


@dataclass
class AudioTrack:
    """Audio track for a scene."""
    voiceover: Optional[str] = None
    voiceover_text: Optional[str] = None
    character: Optional[str] = None
    background_music: Optional[str] = None
    music_volume: float = 0.15
    sfx: List[Dict[str, Any]] = field(default_factory=list)
    voiceover_volume: float = 1.0


class Scene:
    """
    A single scene in an animation project.
    Contains layers, camera, audio, and timing information.
    """

    def __init__(
        self,
        name: str,
        duration: float = 10.0,
        background_color: str = "#1a1a2e",
        resolution: List[int] = None
    ):
        self.id = str(uuid.uuid4())[:8]
        self.name = name
        self.duration = duration
        self.background_color = background_color
        self.resolution = resolution or [1920, 1080]
        self.layers: List[Layer] = []
        self.camera = Camera()
        self.audio = AudioTrack()
        self.transitions_in: List[Dict[str, Any]] = []
        self.transitions_out: List[Dict[str, Any]] = []

    def add_background(
        self,
        asset: str,
        position: List[float] = None,
        scale: float = 1.0,
        animation: Animation = None,
        start_time: float = 0.0
    ) -> Layer:
        """Add a background layer."""
        layer = Layer(
            type=LayerType.BACKGROUND,
            name="Background",
            asset=asset,
            position=position or [0.0, 0.0],
            scale=scale,
            animation=animation,
            start_time=start_time,
            z_index=0
        )
        self.layers.append(layer)
        return layer

    def add_character(
        self,
        rig: str,
        position: List[float] = None,
        scale: float = 1.0,
        animation: str = "idle",
        start_time: float = 0.0,
        end_time: float = None
    ) -> Layer:
        """Add a character layer."""
        layer = Layer(
            type=LayerType.CHARACTER,
            name=f"Character: {rig}",
            asset=rig,
            position=position or [100.0, 400.0],
            scale=scale,
            start_time=start_time,
            end_time=end_time,
            z_index=10,
            properties={
                "rig": rig,
                "animation": animation
            }
        )
        self.layers.append(layer)
        return layer

    def add_text(
        self,
        content: str,
        position: List[float] = None,
        font: str = "Inter",
        size: int = 48,
        color: str = "#ffffff",
        alignment: str = "center",
        animation: Animation = None,
        start_time: float = 0.0,
        duration: float = None
    ) -> Layer:
        """Add a text layer."""
        layer = Layer(
            type=LayerType.TEXT,
            name=f"Text: {content[:30]}",
            asset=None,
            position=position or [960.0, 540.0],
            start_time=start_time,
            end_time=start_time + (duration or self.duration),
            z_index=20,
            animation=animation,
            properties={
                "content": content,
                "font": font,
                "size": size,
                "color": color,
                "alignment": alignment
            }
        )
        self.layers.append(layer)
        return layer

    def add_image(
        self,
        asset: str,
        position: List[float] = None,
        scale: float = 1.0,
        animation: Animation = None,
        start_time: float = 0.0,
        duration: float = None
    ) -> Layer:
        """Add an image layer."""
        layer = Layer(
            type=LayerType.IMAGE,
            name=f"Image: {asset}",
            asset=asset,
            position=position or [0.0, 0.0],
            scale=scale,
            animation=animation,
            start_time=start_time,
            end_time=start_time + (duration or self.duration),
            z_index=15
        )
        self.layers.append(layer)
        return layer

    def add_shape(
        self,
        shape_type: str,
        position: List[float] = None,
        size: List[float] = None,
        color: str = "#ffffff",
        animation: Animation = None,
        start_time: float = 0.0,
        duration: float = None
    ) -> Layer:
        """Add a shape layer (rectangle, circle, line, etc.)."""
        layer = Layer(
            type=LayerType.SHAPE,
            name=f"Shape: {shape_type}",
            asset=None,
            position=position or [0.0, 0.0],
            start_time=start_time,
            end_time=start_time + (duration or self.duration),
            z_index=15,
            animation=animation,
            properties={
                "shape_type": shape_type,
                "size": size or [100.0, 100.0],
                "color": color
            }
        )
        self.layers.append(layer)
        return layer

    def add_drawing(
        self,
        svg_path: str,
        position: List[float] = None,
        scale: float = 1.0,
        animation: Animation = None,
        start_time: float = 0.0,
        duration: float = None
    ) -> Layer:
        """Add an SVG drawing layer with stroke animation support."""
        layer = Layer(
            type=LayerType.DRAWING,
            name=f"Drawing: {svg_path}",
            asset=svg_path,
            position=position or [0.0, 0.0],
            scale=scale,
            animation=animation or Animation(type=AnimationType.DRAW, duration=duration or 2.0),
            start_time=start_time,
            end_time=start_time + (duration or self.duration),
            z_index=15
        )
        self.layers.append(layer)
        return layer

    def add_particle_system(
        self,
        particle_type: str,
        position: List[float] = None,
        emission_rate: int = 10,
        lifetime: float = 2.0,
        color: str = "#ffffff",
        start_time: float = 0.0,
        duration: float = None
    ) -> Layer:
        """Add a particle system layer."""
        layer = Layer(
            type=LayerType.PARTICLE,
            name=f"Particles: {particle_type}",
            asset=None,
            position=position or [960.0, 540.0],
            start_time=start_time,
            end_time=start_time + (duration or self.duration),
            z_index=25,
            properties={
                "particle_type": particle_type,
                "emission_rate": emission_rate,
                "lifetime": lifetime,
                "color": color
            }
        )
        self.layers.append(layer)
        return layer

    def add_video(
        self,
        asset: str,
        position: List[float] = None,
        scale: float = 1.0,
        start_time: float = 0.0,
        duration: float = None,
        trim_start: float = 0.0,
        trim_end: float = None
    ) -> Layer:
        """Add a video layer."""
        layer = Layer(
            type=LayerType.VIDEO,
            name=f"Video: {asset}",
            asset=asset,
            position=position or [0.0, 0.0],
            scale=scale,
            start_time=start_time,
            end_time=start_time + (duration or self.duration),
            z_index=5,
            properties={
                "trim_start": trim_start,
                "trim_end": trim_end
            }
        )
        self.layers.append(layer)
        return layer

    def set_voiceover(
        self,
        text: str,
        character: str = None,
        audio_file: str = None
    ):
        """Set voiceover for this scene."""
        self.audio.voiceover_text = text
        self.audio.character = character
        self.audio.voiceover = audio_file

    def add_background_music(self, music_file: str, volume: float = 0.15):
        """Add background music."""
        self.audio.background_music = music_file
        self.audio.music_volume = volume

    def add_sfx(self, sfx_file: str, time: float, volume: float = 0.5):
        """Add a sound effect at specific time."""
        self.audio.sfx.append({
            "file": sfx_file,
            "time": time,
            "volume": volume
        })

    def set_camera_animation(self, animation: Animation):
        """Set camera animation."""
        self.camera.animation = animation

    def add_transition_in(self, transition_type: str, duration: float = 1.0, **params):
        """Add incoming transition."""
        self.transitions_in.append({
            "type": transition_type,
            "duration": duration,
            **params
        })

    def add_transition_out(self, transition_type: str, duration: float = 1.0, **params):
        """Add outgoing transition."""
        self.transitions_out.append({
            "type": transition_type,
            "duration": duration,
            **params
        })

    def get_layers_at_time(self, time: float) -> List[Layer]:
        """Get all layers visible at a specific time."""
        return [
            layer for layer in self.layers
            if layer.start_time <= time < (layer.end_time or float('inf'))
        ]

    def get_total_duration(self) -> float:
        """Get the actual duration based on layers."""
        max_end = self.duration
        for layer in self.layers:
            if layer.end_time and layer.end_time != float('inf'):
                max_end = max(max_end, layer.end_time)
        return max_end

    def to_dict(self) -> Dict[str, Any]:
        """Serialize scene to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "duration": self.duration,
            "background_color": self.background_color,
            "resolution": self.resolution,
            "layers": [
                {
                    "id": layer.id,
                    "type": layer.type.value,
                    "name": layer.name,
                    "asset": layer.asset,
                    "position": layer.position,
                    "scale": layer.scale,
                    "rotation": layer.rotation,
                    "opacity": layer.opacity,
                    "visible": layer.visible,
                    "z_index": layer.z_index,
                    "start_time": layer.start_time,
                    "end_time": layer.end_time if layer.end_time != float('inf') else None,
                    "animation": {
                        "type": layer.animation.type.value,
                        "start_time": layer.animation.start_time,
                        "duration": layer.animation.duration,
                        "easing": layer.animation.easing,
                        "parameters": layer.animation.parameters,
                        "keyframes": layer.animation.keyframes
                    } if layer.animation else None,
                    "properties": layer.properties
                }
                for layer in self.layers
            ],
            "camera": {
                "position": self.camera.position,
                "zoom": self.camera.zoom,
                "rotation": self.camera.rotation,
                "animation": {
                    "type": self.camera.animation.type.value,
                    "start_time": self.camera.animation.start_time,
                    "duration": self.camera.animation.duration,
                    "easing": self.camera.animation.easing,
                    "parameters": self.camera.animation.parameters,
                    "keyframes": self.camera.animation.keyframes
                } if self.camera.animation else None
            },
            "audio": {
                "voiceover": self.audio.voiceover,
                "voiceover_text": self.audio.voiceover_text,
                "character": self.audio.character,
                "background_music": self.audio.background_music,
                "music_volume": self.audio.music_volume,
                "sfx": self.audio.sfx,
                "voiceover_volume": self.audio.voiceover_volume
            },
            "transitions_in": self.transitions_in,
            "transitions_out": self.transitions_out
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Scene':
        """Deserialize scene from dictionary."""
        scene = cls(
            name=data["name"],
            duration=data["duration"],
            background_color=data.get("background_color", "#1a1a2e"),
            resolution=data.get("resolution", [1920, 1080])
        )
        scene.id = data.get("id", scene.id)

        for layer_data in data.get("layers", []):
            layer = Layer(
                id=layer_data.get("id", str(uuid.uuid4())[:8]),
                type=LayerType(layer_data["type"]),
                name=layer_data.get("name", ""),
                asset=layer_data.get("asset"),
                position=layer_data.get("position", [0.0, 0.0]),
                scale=layer_data.get("scale", 1.0),
                rotation=layer_data.get("rotation", 0.0),
                opacity=layer_data.get("opacity", 1.0),
                visible=layer_data.get("visible", True),
                z_index=layer_data.get("z_index", 0),
                start_time=layer_data.get("start_time", 0.0),
                end_time=layer_data.get("end_time"),
                properties=layer_data.get("properties", {})
            )
            if layer.end_time is None:
                layer.end_time = float('inf')

            anim_data = layer_data.get("animation")
            if anim_data:
                layer.animation = Animation(
                    type=AnimationType(anim_data["type"]),
                    start_time=anim_data.get("start_time", 0.0),
                    duration=anim_data.get("duration", 1.0),
                    easing=anim_data.get("easing", "ease-in-out"),
                    parameters=anim_data.get("parameters", {}),
                    keyframes=anim_data.get("keyframes", [])
                )

            scene.layers.append(layer)

        cam_data = data.get("camera", {})
        scene.camera = Camera(
            position=cam_data.get("position", [960.0, 540.0]),
            zoom=cam_data.get("zoom", 1.0),
            rotation=cam_data.get("rotation", 0.0)
        )
        cam_anim = cam_data.get("animation")
        if cam_anim:
            scene.camera.animation = Animation(
                type=AnimationType(cam_anim["type"]),
                start_time=cam_anim.get("start_time", 0.0),
                duration=cam_anim.get("duration", 1.0),
                easing=cam_anim.get("easing", "ease-in-out"),
                parameters=cam_anim.get("parameters", {}),
                keyframes=cam_anim.get("keyframes", [])
            )

        audio_data = data.get("audio", {})
        scene.audio = AudioTrack(
            voiceover=audio_data.get("voiceover"),
            voiceover_text=audio_data.get("voiceover_text"),
            character=audio_data.get("character"),
            background_music=audio_data.get("background_music"),
            music_volume=audio_data.get("music_volume", 0.15),
            sfx=audio_data.get("sfx", []),
            voiceover_volume=audio_data.get("voiceover_volume", 1.0)
        )

        scene.transitions_in = data.get("transitions_in", [])
        scene.transitions_out = data.get("transitions_out", [])

        return scene