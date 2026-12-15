"""
Advanced 2D Animation Studio - Scene Composition Tests
"""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.scene import (
    Scene, Layer, LayerType, Animation, AnimationType,
    Camera, AudioTrack
)


class TestScene:
    """Test Scene functionality."""

    def test_scene_creation(self):
        """Test basic scene creation."""
        scene = Scene("Test Scene", duration=10.0)
        assert scene.name == "Test Scene"
        assert scene.duration == 10.0
        assert scene.background_color == "#1a1a2e"
        assert scene.resolution == [1920, 1080]
        assert len(scene.layers) == 0

    def test_scene_custom_settings(self):
        """Test scene with custom settings."""
        scene = Scene(
            "Custom",
            duration=5.0,
            background_color="#ffffff",
            resolution=[1280, 720]
        )
        assert scene.duration == 5.0
        assert scene.background_color == "#ffffff"
        assert scene.resolution == [1280, 720]

    def test_add_background(self):
        """Test adding background layer."""
        scene = Scene("Test", duration=10)
        layer = scene.add_background("bg.png", position=[100, 100], scale=1.5)

        assert len(scene.layers) == 1
        assert layer.type == LayerType.BACKGROUND
        assert layer.asset == "bg.png"
        assert layer.position == [100, 100]
        assert layer.scale == 1.5
        assert layer.z_index == 0

    def test_add_character(self):
        """Test adding character layer."""
        scene = Scene("Test", duration=10)
        layer = scene.add_character("professor", position=[200, 300], animation="wave")

        assert len(scene.layers) == 1
        assert layer.type == LayerType.CHARACTER
        assert layer.asset == "professor"
        assert layer.properties["rig"] == "professor"
        assert layer.properties["animation"] == "wave"
        assert layer.z_index == 10

    def test_add_text(self):
        """Test adding text layer."""
        scene = Scene("Test", duration=10)
        layer = scene.add_text(
            "Hello World",
            position=[500, 500],
            font="Arial",
            size=36,
            color="#ff0000",
            alignment="left"
        )

        assert len(scene.layers) == 1
        assert layer.type == LayerType.TEXT
        assert layer.properties["content"] == "Hello World"
        assert layer.properties["font"] == "Arial"
        assert layer.properties["size"] == 36
        assert layer.properties["color"] == "#ff0000"
        assert layer.properties["alignment"] == "left"
        assert layer.z_index == 20

    def test_add_image(self):
        """Test adding image layer."""
        scene = Scene("Test", duration=10)
        layer = scene.add_image("photo.jpg", position=[100, 100], scale=0.5)

        assert layer.type == LayerType.IMAGE
        assert layer.asset == "photo.jpg"
        assert layer.scale == 0.5
        assert layer.z_index == 15

    def test_add_shape(self):
        """Test adding shape layer."""
        scene = Scene("Test", duration=10)
        layer = scene.add_shape("circle", position=[200, 200], size=[50, 50], color="#00ff00")

        assert layer.type == LayerType.SHAPE
        assert layer.properties["shape_type"] == "circle"
        assert layer.properties["size"] == [50, 50]
        assert layer.properties["color"] == "#00ff00"

    def test_add_drawing(self):
        """Test adding SVG drawing layer."""
        scene = Scene("Test", duration=10)
        layer = scene.add_drawing("diagram.svg", animation_type="draw")

        assert layer.type == LayerType.DRAWING
        assert layer.asset == "diagram.svg"
        assert layer.animation is not None
        assert layer.animation.type == AnimationType.DRAW

    def test_add_particle_system(self):
        """Test adding particle system."""
        scene = Scene("Test", duration=10)
        layer = scene.add_particle_system(
            "sparkles",
            position=[300, 300],
            emission_rate=30,
            lifetime=3.0,
            color="#ffff00"
        )

        assert layer.type == LayerType.PARTICLE
        assert layer.properties["particle_type"] == "sparkles"
        assert layer.properties["emission_rate"] == 30
        assert layer.properties["lifetime"] == 3.0
        assert layer.properties["color"] == "#ffff00"
        assert layer.z_index == 25

    def test_add_video(self):
        """Test adding video layer."""
        scene = Scene("Test", duration=10)
        layer = scene.add_video("clip.mp4", trim_start=1.0, trim_end=5.0)

        assert layer.type == LayerType.VIDEO
        assert layer.asset == "clip.mp4"
        assert layer.properties["trim_start"] == 1.0
        assert layer.properties["trim_end"] == 5.0

    def test_voiceover(self):
        """Test setting voiceover."""
        scene = Scene("Test", duration=10)
        scene.set_voiceover("Hello world", character="professor", audio_file="voice.wav")

        assert scene.audio.voiceover_text == "Hello world"
        assert scene.audio.character == "professor"
        assert scene.audio.voiceover == "voice.wav"

    def test_background_music(self):
        """Test adding background music."""
        scene = Scene("Test", duration=10)
        scene.add_background_music("music.mp3", volume=0.2)

        assert scene.audio.background_music == "music.mp3"
        assert scene.audio.music_volume == 0.2

    def test_sfx(self):
        """Test adding sound effects."""
        scene = Scene("Test", duration=10)
        scene.add_sfx("pop.wav", time=2.5, volume=0.8)

        assert len(scene.audio.sfx) == 1
        assert scene.audio.sfx[0]["file"] == "pop.wav"
        assert scene.audio.sfx[0]["time"] == 2.5
        assert scene.audio.sfx[0]["volume"] == 0.8

    def test_camera_animation(self):
        """Test camera animation."""
        scene = Scene("Test", duration=10)
        anim = Animation(type=AnimationType.ZOOM_IN, duration=2.0)
        scene.set_camera_animation(anim)

        assert scene.camera.animation is not None
        assert scene.camera.animation.type == AnimationType.ZOOM_IN

    def test_transitions(self):
        """Test scene transitions."""
        scene = Scene("Test", duration=10)
        scene.add_transition_in("fade", duration=1.0)
        scene.add_transition_out("wipe", duration=0.5, direction="left")

        assert len(scene.transitions_in) == 1
        assert scene.transitions_in[0]["type"] == "fade"
        assert len(scene.transitions_out) == 1
        assert scene.transitions_out[0]["type"] == "wipe"
        assert scene.transitions_out[0]["direction"] == "left"

    def test_get_layers_at_time(self):
        """Test getting layers active at specific time."""
        scene = Scene("Test", duration=10)

        # Layer active from 0-5
        layer1 = scene.add_text("Early", start_time=0, duration=5)
        # Layer active from 3-8
        layer2 = scene.add_text("Middle", start_time=3, duration=5)
        # Layer active from 7-10
        layer3 = scene.add_text("Late", start_time=7, duration=3)

        # At time 2, only layer1
        active = scene.get_layers_at_time(2)
        assert len(active) == 1
        assert active[0].properties["content"] == "Early"

        # At time 4, layer1 and layer2
        active = scene.get_layers_at_time(4)
        assert len(active) == 2

        # At time 8, layer2 and layer3
        active = scene.get_layers_at_time(8)
        assert len(active) == 2

    def test_get_total_duration(self):
        """Test getting actual scene duration from layers."""
        scene = Scene("Test", duration=5)

        # Add layer that extends beyond scene duration
        scene.add_text("Long", start_time=0, duration=10)

        assert scene.get_total_duration() == 10

    def test_scene_serialization(self):
        """Test scene to_dict and from_dict."""
        scene = Scene("Test Scene", duration=10)
        scene.add_background("bg.png")
        scene.add_text("Hello", position=[100, 100])
        scene.add_character("professor")
        scene.set_voiceover("Hello there", character="professor")
        scene.add_transition_in("fade", duration=1.0)

        data = scene.to_dict()
        assert data["name"] == "Test Scene"
        assert data["duration"] == 10
        assert len(data["layers"]) == 3
        assert data["audio"]["voiceover_text"] == "Hello there"
        assert len(data["transitions_in"]) == 1

        # Deserialize
        scene2 = Scene.from_dict(data)
        assert scene2.name == "Test Scene"
        assert scene2.duration == 10
        assert len(scene2.layers) == 3
        assert scene2.audio.voiceover_text == "Hello there"
        assert len(scene2.transitions_in) == 1


class TestLayer:
    """Test Layer dataclass."""

    def test_layer_creation(self):
        """Test layer creation with defaults."""
        layer = Layer(
            type=LayerType.IMAGE,
            name="Test Layer",
            asset="test.png"
        )
        assert layer.type == LayerType.IMAGE
        assert layer.name == "Test Layer"
        assert layer.asset == "test.png"
        assert layer.position == [0.0, 0.0]
        assert layer.scale == 1.0
        assert layer.opacity == 1.0
        assert layer.visible is True
        assert layer.z_index == 0
        assert layer.end_time == float('inf')

    def test_layer_with_animation(self):
        """Test layer with animation."""
        anim = Animation(type=AnimationType.FADE_IN, duration=1.0)
        layer = Layer(type=LayerType.TEXT, animation=anim, start_time=2.0)
        assert layer.animation is not None
        assert layer.animation.type == AnimationType.FADE_IN
        assert layer.start_time == 2.0


class TestAnimation:
    """Test Animation dataclass."""

    def test_animation_creation(self):
        """Test animation creation."""
        anim = Animation(
            type=AnimationType.SLIDE_UP,
            start_time=1.0,
            duration=2.0,
            easing="ease-out",
            parameters={"distance": 50}
        )
        assert anim.type == AnimationType.SLIDE_UP
        assert anim.start_time == 1.0
        assert anim.duration == 2.0
        assert anim.easing == "ease-out"
        assert anim.parameters["distance"] == 50

    def test_animation_with_keyframes(self):
        """Test animation with keyframes."""
        anim = Animation(
            type=AnimationType.CUSTOM,
            keyframes=[
                {"time": 0, "value": 0},
                {"time": 0.5, "value": 100},
                {"time": 1.0, "value": 0}
            ]
        )
        assert len(anim.keyframes) == 3
        assert anim.keyframes[1]["value"] == 100


class TestCamera:
    """Test Camera dataclass."""

    def test_camera_defaults(self):
        """Test camera default values."""
        cam = Camera()
        assert cam.position == [960.0, 540.0]
        assert cam.zoom == 1.0
        assert cam.rotation == 0.0
        assert cam.animation is None
        assert cam.target is None


class TestAudioTrack:
    """Test AudioTrack dataclass."""

    def test_audio_track_defaults(self):
        """Test audio track defaults."""
        track = AudioTrack()
        assert track.voiceover is None
        assert track.voiceover_text is None
        assert track.character is None
        assert track.background_music is None
        assert track.music_volume == 0.15
        assert track.sfx == []
        assert track.voiceover_volume == 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])