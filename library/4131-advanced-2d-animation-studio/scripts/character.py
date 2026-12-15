"""
Advanced 2D Animation Studio - Character Module
"""

import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path
import uuid


@dataclass
class Bone:
    """A single bone in a character rig."""
    name: str
    parent: Optional[str] = None
    position: List[float] = field(default_factory=lambda: [0.0, 0.0])
    length: float = 50.0
    angle: float = 0.0
    scale: float = 1.0
    constraints: Dict[str, Any] = field(default_factory=dict)
    ik_target: Optional[str] = None


@dataclass
class Sprite:
    """A sprite/image for a character body part."""
    name: str
    bone: str
    image_path: str
    offset: List[float] = field(default_factory=lambda: [0.0, 0.0])
    pivot: List[float] = field(default_factory=lambda: [0.5, 0.5])
    z_offset: int = 0


@dataclass
class Expression:
    """A facial expression with sprite overrides."""
    name: str
    sprite_overrides: Dict[str, str] = field(default_factory=dict)  # bone_name -> image_path
    blend_time: float = 0.2


@dataclass
class Viseme:
    """A viseme (mouth shape) for lip-sync."""
    phoneme: str  # e.g., "A", "I", "U", "E", "O", "M", "F", "TH"
    sprite_overrides: Dict[str, str] = field(default_factory=dict)
    duration: float = 0.1


@dataclass
class CharacterAnimation:
    """A pre-baked character animation."""
    name: str
    duration: float
    frames: List[Dict[str, Any]]  # Frame data: bone positions, rotations, sprite swaps
    loop: bool = False
    speed: float = 1.0


class CharacterRig:
    """
    Character rig definition with bones, sprites, expressions, and animations.
    """

    def __init__(self, rig_id: str, name: str = ""):
        self.id = rig_id
        self.name = name or rig_id
        self.description = ""
        self.bones: Dict[str, Bone] = {}
        self.sprites: Dict[str, Sprite] = {}
        self.expressions: Dict[str, Expression] = {}
        self.visemes: Dict[str, Viseme] = {}
        self.animations: Dict[str, CharacterAnimation] = {}
        self.root_bone: Optional[str] = None
        self.default_scale: float = 1.0
        self.pivot: List[float] = [0.5, 0.5]

    def add_bone(self, bone: Bone):
        """Add a bone to the rig."""
        self.bones[bone.name] = bone
        if bone.parent is None and self.root_bone is None:
            self.root_bone = bone.name

    def add_sprite(self, sprite: Sprite):
        """Add a sprite to the rig."""
        self.sprites[sprite.name] = sprite

    def add_expression(self, expression: Expression):
        """Add an expression."""
        self.expressions[expression.name] = expression

    def add_viseme(self, viseme: Viseme):
        """Add a viseme for lip-sync."""
        self.visemes[viseme.phoneme] = viseme

    def add_animation(self, animation: CharacterAnimation):
        """Add a pre-baked animation."""
        self.animations[animation.name] = animation

    def get_bone_hierarchy(self) -> List[str]:
        """Get bones in hierarchical order (parents before children)."""
        result = []
        visited = set()

        def visit(bone_name: str):
            if bone_name in visited:
                return
            visited.add(bone_name)
            bone = self.bones[bone_name]
            if bone.parent:
                visit(bone.parent)
            result.append(bone_name)

        if self.root_bone:
            visit(self.root_bone)

        # Add any unvisited bones
        for bone_name in self.bones:
            if bone_name not in visited:
                visit(bone_name)

        return result

    def to_dict(self) -> Dict[str, Any]:
        """Serialize rig to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "root_bone": self.root_bone,
            "default_scale": self.default_scale,
            "pivot": self.pivot,
            "bones": {
                name: {
                    "name": bone.name,
                    "parent": bone.parent,
                    "position": bone.position,
                    "length": bone.length,
                    "angle": bone.angle,
                    "scale": bone.scale,
                    "constraints": bone.constraints,
                    "ik_target": bone.ik_target
                }
                for name, bone in self.bones.items()
            },
            "sprites": {
                name: {
                    "name": sprite.name,
                    "bone": sprite.bone,
                    "image_path": sprite.image_path,
                    "offset": sprite.offset,
                    "pivot": sprite.pivot,
                    "z_offset": sprite.z_offset
                }
                for name, sprite in self.sprites.items()
            },
            "expressions": {
                name: {
                    "name": expr.name,
                    "sprite_overrides": expr.sprite_overrides,
                    "blend_time": expr.blend_time
                }
                for name, expr in self.expressions.items()
            },
            "visemes": {
                name: {
                    "phoneme": viseme.phoneme,
                    "sprite_overrides": viseme.sprite_overrides,
                    "duration": viseme.duration
                }
                for name, viseme in self.visemes.items()
            },
            "animations": {
                name: {
                    "name": anim.name,
                    "duration": anim.duration,
                    "frames": anim.frames,
                    "loop": anim.loop,
                    "speed": anim.speed
                }
                for name, anim in self.animations.items()
            }
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CharacterRig':
        """Deserialize rig from dictionary."""
        rig = cls(data["id"], data.get("name", ""))
        rig.description = data.get("description", "")
        rig.root_bone = data.get("root_bone")
        rig.default_scale = data.get("default_scale", 1.0)
        rig.pivot = data.get("pivot", [0.5, 0.5])

        for name, bone_data in data.get("bones", {}).items():
            rig.bones[name] = Bone(
                name=bone_data["name"],
                parent=bone_data.get("parent"),
                position=bone_data.get("position", [0.0, 0.0]),
                length=bone_data.get("length", 50.0),
                angle=bone_data.get("angle", 0.0),
                scale=bone_data.get("scale", 1.0),
                constraints=bone_data.get("constraints", {}),
                ik_target=bone_data.get("ik_target")
            )

        for name, sprite_data in data.get("sprites", {}).items():
            rig.sprites[name] = Sprite(
                name=sprite_data["name"],
                bone=sprite_data["bone"],
                image_path=sprite_data["image_path"],
                offset=sprite_data.get("offset", [0.0, 0.0]),
                pivot=sprite_data.get("pivot", [0.5, 0.5]),
                z_offset=sprite_data.get("z_offset", 0)
            )

        for name, expr_data in data.get("expressions", {}).items():
            rig.expressions[name] = Expression(
                name=expr_data["name"],
                sprite_overrides=expr_data.get("sprite_overrides", {}),
                blend_time=expr_data.get("blend_time", 0.2)
            )

        for name, viseme_data in data.get("visemes", {}).items():
            rig.visemes[name] = Viseme(
                phoneme=viseme_data["phoneme"],
                sprite_overrides=viseme_data.get("sprite_overrides", {}),
                duration=viseme_data.get("duration", 0.1)
            )

        for name, anim_data in data.get("animations", {}).items():
            rig.animations[name] = CharacterAnimation(
                name=anim_data["name"],
                duration=anim_data["duration"],
                frames=anim_data["frames"],
                loop=anim_data.get("loop", False),
                speed=anim_data.get("speed", 1.0)
            )

        return rig

    @classmethod
    def load(cls, rig_path: Path) -> Optional['CharacterRig']:
        """Load a character rig from directory."""
        rig_file = rig_path / "rig.json"
        if not rig_file.exists():
            return None

        with open(rig_file, 'r') as f:
            data = json.load(f)

        rig = cls.from_dict(data)

        # Load sprites from files
        sprites_dir = rig_path / "sprites"
        if sprites_dir.exists():
            for sprite_file in sprites_dir.glob("*.png"):
                # Sprites are referenced by path in rig.json
                pass

        # Load animations
        anim_dir = rig_path / "animations"
        if anim_dir.exists():
            for anim_file in anim_dir.glob("*.json"):
                with open(anim_file, 'r') as f:
                    anim_data = json.load(f)
                rig.animations[anim_data["name"]] = CharacterAnimation(**anim_data)

        return rig

    def save(self, rig_path: Path):
        """Save character rig to directory."""
        rig_path.mkdir(parents=True, exist_ok=True)
        (rig_path / "sprites").mkdir(exist_ok=True)
        (rig_path / "animations").mkdir(exist_ok=True)
        (rig_path / "visemes").mkdir(exist_ok=True)

        with open(rig_path / "rig.json", 'w') as f:
            json.dump(self.to_dict(), f, indent=2)


class Character:
    """
    Runtime character instance with pose, animation state, and lip-sync.
    """

    def __init__(self, rig: CharacterRig, character_id: str = None):
        self.rig = rig
        self.id = character_id or str(uuid.uuid4())[:8]
        self.position: List[float] = [0.0, 0.0]
        self.scale: float = 1.0
        self.rotation: float = 0.0
        self.opacity: float = 1.0
        self.visible: bool = True

        # Animation state
        self.current_animation: Optional[str] = None
        self.animation_time: float = 0.0
        self.animation_speed: float = 1.0
        self.loop_animation: bool = False

        # Pose state (bone overrides)
        self.bone_poses: Dict[str, Dict[str, float]] = {}  # bone_name -> {position, angle, scale}

        # Expression state
        self.current_expression: str = "neutral"
        self.expression_blend: float = 1.0

        # Lip-sync state
        self.current_viseme: str = "silence"
        self.viseme_blend: float = 1.0
        self.lip_sync_queue: List[Dict[str, Any]] = []

    def set_pose(self, bone_name: str, position: List[float] = None, angle: float = None, scale: float = None):
        """Set a bone pose override."""
        if bone_name not in self.bone_poses:
            self.bone_poses[bone_name] = {}
        if position is not None:
            self.bone_poses[bone_name]["position"] = position
        if angle is not None:
            self.bone_poses[bone_name]["angle"] = angle
        if scale is not None:
            self.bone_poses[bone_name]["scale"] = scale

    def reset_pose(self, bone_name: str = None):
        """Reset bone pose to rig default."""
        if bone_name:
            self.bone_poses.pop(bone_name, None)
        else:
            self.bone_poses.clear()

    def play_animation(self, animation_name: str, loop: bool = False, speed: float = 1.0, start_time: float = 0.0):
        """Play a pre-baked animation."""
        if animation_name in self.rig.animations:
            self.current_animation = animation_name
            self.animation_time = start_time
            self.loop_animation = loop
            self.animation_speed = speed
        else:
            raise ValueError(f"Animation '{animation_name}' not found in rig")

    def stop_animation(self):
        """Stop current animation."""
        self.current_animation = None
        self.animation_time = 0.0

    def update_animation(self, dt: float):
        """Update animation state by delta time."""
        if self.current_animation:
            anim = self.rig.animations[self.current_animation]
            self.animation_time += dt * self.animation_speed

            if self.animation_time >= anim.duration:
                if self.loop_animation:
                    self.animation_time = self.animation_time % anim.duration
                else:
                    self.animation_time = anim.duration
                    self.current_animation = None

    def set_expression(self, expression_name: str, blend_time: float = None):
        """Set facial expression."""
        if expression_name in self.rig.expressions:
            self.current_expression = expression_name
            self.expression_blend = 0.0
            expr = self.rig.expressions[expression_name]
            self.expression_blend_target = 1.0
            self.expression_blend_speed = 1.0 / (blend_time or expr.blend_time)
        else:
            raise ValueError(f"Expression '{expression_name}' not found")

    def update_expression(self, dt: float):
        """Update expression blend."""
        if hasattr(self, 'expression_blend_target'):
            self.expression_blend += self.expression_blend_speed * dt
            if self.expression_blend >= self.expression_blend_target:
                self.expression_blend = self.expression_blend_target
                delattr(self, 'expression_blend_target')
                delattr(self, 'expression_blend_speed')

    def animate_lip_sync(self, text: str = None, audio_file: str = None, voice: str = "en-US"):
        """
        Generate lip-sync animation from text or audio file.
        Returns a queue of visemes with timings.
        """
        # This is a simplified implementation
        # In production, would use phoneme alignment from TTS or audio analysis

        if text:
            # Simple text-based lip-sync approximation
            words = text.split()
            self.lip_sync_queue = []

            time = 0.0
            for word in words:
                # Rough estimate: 0.15s per word + pauses
                word_duration = max(0.2, len(word) * 0.05)

                # Cycle through basic visemes for the word
                for i, char in enumerate(word.lower()):
                    if char in 'aeiou':
                        phoneme = char.upper()
                    elif char in 'mnpb':
                        phoneme = 'M'
                    elif char in 'fv':
                        phoneme = 'F'
                    elif char in 'th':
                        phoneme = 'TH'
                    else:
                        phoneme = 'silence'

                    if phoneme in self.rig.visemes:
                        viseme = self.rig.visemes[phoneme]
                        self.lip_sync_queue.append({
                            "viseme": phoneme,
                            "start_time": time + i * 0.05,
                            "duration": viseme.duration
                        })

                time += word_duration + 0.1  # Inter-word pause

        return self.lip_sync_queue

    def update_lip_sync(self, dt: float, current_time: float):
        """Update lip-sync state based on queue."""
        if not self.lip_sync_queue:
            self.current_viseme = "silence"
            return

        # Find active viseme
        active = None
        for item in self.lip_sync_queue:
            if item["start_time"] <= current_time < item["start_time"] + item["duration"]:
                active = item
                break

        if active:
            self.current_viseme = active["viseme"]
            self.viseme_blend = 1.0
        else:
            # Check if we're between visemes
            self.current_viseme = "silence"
            self.viseme_blend = 0.0

    def get_bone_transform(self, bone_name: str) -> Dict[str, Any]:
        """Get final bone transform (rig default + animation + pose overrides)."""
        bone = self.rig.bones.get(bone_name)
        if not bone:
            return {"position": [0, 0], "angle": 0, "scale": 1}

        # Start with rig default
        transform = {
            "position": list(bone.position),
            "angle": bone.angle,
            "scale": bone.scale
        }

        # Apply animation frame if playing
        if self.current_animation:
            anim = self.rig.animations[self.current_animation]
            frame_idx = int(self.animation_time / anim.duration * len(anim.frames))
            frame_idx = min(frame_idx, len(anim.frames) - 1)
            frame = anim.frames[frame_idx]
            if bone_name in frame:
                frame_data = frame[bone_name]
                if "position" in frame_data:
                    transform["position"] = frame_data["position"]
                if "angle" in frame_data:
                    transform["angle"] = frame_data["angle"]
                if "scale" in frame_data:
                    transform["scale"] = frame_data["scale"]

        # Apply pose overrides
        if bone_name in self.bone_poses:
            pose = self.bone_poses[bone_name]
            if "position" in pose:
                transform["position"] = pose["position"]
            if "angle" in pose:
                transform["angle"] = pose["angle"]
            if "scale" in pose:
                transform["scale"] = pose["scale"]

        return transform

    def get_sprite_for_bone(self, bone_name: str) -> Optional[str]:
        """Get the current sprite image path for a bone (considering expression/viseme)."""
        # Check viseme override first (highest priority)
        if self.current_viseme in self.rig.visemes:
            viseme = self.rig.visemes[self.current_viseme]
            for sprite_name, sprite_path in viseme.sprite_overrides.items():
                sprite = self.rig.sprites.get(sprite_name)
                if sprite and sprite.bone == bone_name:
                    return sprite_path

        # Check expression override
        if self.current_expression in self.rig.expressions:
            expr = self.rig.expressions[self.current_expression]
            for sprite_name, sprite_path in expr.sprite_overrides.items():
                sprite = self.rig.sprites.get(sprite_name)
                if sprite and sprite.bone == bone_name:
                    return sprite_path

        # Default sprite
        for sprite in self.rig.sprites.values():
            if sprite.bone == bone_name:
                return sprite.image_path

        return None

    def to_dict(self) -> Dict[str, Any]:
        """Serialize character state."""
        return {
            "id": self.id,
            "rig_id": self.rig.id,
            "position": self.position,
            "scale": self.scale,
            "rotation": self.rotation,
            "opacity": self.opacity,
            "visible": self.visible,
            "current_animation": self.current_animation,
            "animation_time": self.animation_time,
            "animation_speed": self.animation_speed,
            "loop_animation": self.loop_animation,
            "current_expression": self.current_expression,
            "current_viseme": self.current_viseme,
            "bone_poses": self.bone_poses
        }


def create_professor_rig() -> CharacterRig:
    """Create the default professor character rig."""
    rig = CharacterRig("professor", "Professor")
    rig.description = "Academic/explainer character with glasses and pointer"

    # Bones (simplified 2D rig)
    bones = [
        Bone("root", None, [0, 0], 0, 0),
        Bone("spine", "root", [0, -50], 100, -90),
        Bone("neck", "spine", [0, -100], 30, -90),
        Bone("head", "neck", [0, -130], 40, -90),
        Bone("left_shoulder", "spine", [-30, -80], 0, 0),
        Bone("left_arm", "left_shoulder", [-30, -80], 60, 0),
        Bone("left_forearm", "left_arm", [30, -80], 50, 0),
        Bone("left_hand", "left_forearm", [80, -80], 20, 0),
        Bone("right_shoulder", "spine", [30, -80], 0, 0),
        Bone("right_arm", "right_shoulder", [30, -80], 60, 180),
        Bone("right_forearm", "right_arm", [-30, -80], 50, 0),
        Bone("right_hand", "right_forearm", [-80, -80], 20, 0),
        Bone("left_hip", "root", [-20, 50], 0, 0),
        Bone("left_leg", "left_hip", [-20, 50], 70, 90),
        Bone("left_foot", "left_leg", [-20, 120], 30, 90),
        Bone("right_hip", "root", [20, 50], 0, 0),
        Bone("right_leg", "right_hip", [20, 50], 70, 90),
        Bone("right_foot", "right_leg", [20, 120], 30, 90),
    ]
    for bone in bones:
        rig.add_bone(bone)

    # Sprites (placeholder paths)
    sprites = [
        Sprite("head", "head", "head.png", [0, -20], [0.5, 0.8]),
        Sprite("hair", "head", "hair.png", [0, -25], [0.5, 0.5]),
        Sprite("glasses", "head", "glasses.png", [0, -15], [0.5, 0.5]),
        Sprite("face_neutral", "head", "face_neutral.png", [0, -10], [0.5, 0.6]),
        Sprite("face_happy", "head", "face_happy.png", [0, -10], [0.5, 0.6]),
        Sprite("face_surprised", "head", "face_surprised.png", [0, -10], [0.5, 0.6]),
        Sprite("face_thinking", "head", "face_thinking.png", [0, -10], [0.5, 0.6]),
        Sprite("mouth_neutral", "head", "mouth_neutral.png", [0, 5], [0.5, 0.5]),
        Sprite("mouth_smile", "head", "mouth_smile.png", [0, 5], [0.5, 0.5]),
        Sprite("mouth_open", "head", "mouth_open.png", [0, 5], [0.5, 0.5]),
        Sprite("torso", "spine", "torso.png", [0, -20], [0.5, 0.5]),
        Sprite("left_arm_upper", "left_arm", "arm_upper.png", [0, 0], [0.5, 0.0]),
        Sprite("left_arm_lower", "left_forearm", "arm_lower.png", [0, 0], [0.5, 0.0]),
        Sprite("left_hand", "left_hand", "hand.png", [0, 0], [0.5, 0.5]),
        Sprite("right_arm_upper", "right_arm", "arm_upper.png", [0, 0], [0.5, 0.0]),
        Sprite("right_arm_lower", "right_forearm", "arm_lower.png", [0, 0], [0.5, 0.0]),
        Sprite("right_hand", "right_hand", "hand.png", [0, 0], [0.5, 0.5]),
        Sprite("left_leg_upper", "left_leg", "leg_upper.png", [0, 0], [0.5, 0.0]),
        Sprite("left_leg_lower", "left_foot", "leg_lower.png", [0, 0], [0.5, 0.0]),
        Sprite("left_shoe", "left_foot", "shoe.png", [0, 10], [0.5, 0.5]),
        Sprite("right_leg_upper", "right_leg", "leg_upper.png", [0, 0], [0.5, 0.0]),
        Sprite("right_leg_lower", "right_foot", "leg_lower.png", [0, 0], [0.5, 0.0]),
        Sprite("right_shoe", "right_foot", "shoe.png", [0, 10], [0.5, 0.5]),
        Sprite("pointer", "right_hand", "pointer.png", [15, 0], [0.0, 0.5]),
    ]
    for sprite in sprites:
        rig.add_sprite(sprite)

    # Expressions
    rig.add_expression(Expression("neutral", {"face_neutral": "face_neutral.png", "mouth_neutral": "mouth_neutral.png"}))
    rig.add_expression(Expression("happy", {"face_neutral": "face_happy.png", "mouth_neutral": "mouth_smile.png"}))
    rig.add_expression(Expression("surprised", {"face_neutral": "face_surprised.png", "mouth_neutral": "mouth_open.png"}))
    rig.add_expression(Expression("thinking", {"face_neutral": "face_thinking.png", "mouth_neutral": "mouth_neutral.png"}))

    # Visemes for lip-sync
    visemes = [
        Viseme("A", {"mouth_neutral": "mouth_open.png"}),
        Viseme("I", {"mouth_neutral": "mouth_smile.png"}),
        Viseme("U", {"mouth_neutral": "mouth_open.png"}),
        Viseme("E", {"mouth_neutral": "mouth_open.png"}),
        Viseme("O", {"mouth_neutral": "mouth_open.png"}),
        Viseme("M", {"mouth_neutral": "mouth_neutral.png"}),
        Viseme("F", {"mouth_neutral": "mouth_open.png"}),
        Viseme("TH", {"mouth_neutral": "mouth_open.png"}),
        Viseme("silence", {"mouth_neutral": "mouth_neutral.png"}),
    ]
    for viseme in visemes:
        rig.add_viseme(viseme)

    # Basic animations
    rig.add_animation(CharacterAnimation("idle", 4.0, [
        {"head": {"angle": 0}, "left_arm": {"angle": 10}, "right_arm": {"angle": -10}},
        {"head": {"angle": 2}, "left_arm": {"angle": 5}, "right_arm": {"angle": -5}},
        {"head": {"angle": -1}, "left_arm": {"angle": 8}, "right_arm": {"angle": -8}},
        {"head": {"angle": 0}, "left_arm": {"angle": 10}, "right_arm": {"angle": -10}},
    ], loop=True))

    rig.add_animation(CharacterAnimation("wave", 2.0, [
        {"right_arm": {"angle": -90}, "right_forearm": {"angle": 45}, "right_hand": {"angle": 0}},
        {"right_arm": {"angle": -90}, "right_forearm": {"angle": 90}, "right_hand": {"angle": 20}},
        {"right_arm": {"angle": -90}, "right_forearm": {"angle": 45}, "right_hand": {"angle": -20}},
        {"right_arm": {"angle": -90}, "right_forearm": {"angle": 90}, "right_hand": {"angle": 20}},
        {"right_arm": {"angle": -10}, "right_forearm": {"angle": 0}, "right_hand": {"angle": 0}},
    ]))

    rig.add_animation(CharacterAnimation("explain", 3.0, [
        {"right_arm": {"angle": -45}, "right_forearm": {"angle": 30}, "right_hand": {"angle": 0}, "pointer": {"angle": 0}},
        {"right_arm": {"angle": -60}, "right_forearm": {"angle": 60}, "right_hand": {"angle": 0}, "pointer": {"angle": 15}},
        {"right_arm": {"angle": -45}, "right_forearm": {"angle": 30}, "right_hand": {"angle": 0}, "pointer": {"angle": -10}},
        {"right_arm": {"angle": -45}, "right_forearm": {"angle": 30}, "right_hand": {"angle": 0}, "pointer": {"angle": 0}},
    ], loop=True))

    rig.add_animation(CharacterAnimation("walk", 1.0, [
        {"left_leg": {"angle": 100}, "right_leg": {"angle": 80}, "left_arm": {"angle": -20}, "right_arm": {"angle": 20}},
        {"left_leg": {"angle": 80}, "right_leg": {"angle": 100}, "left_arm": {"angle": 20}, "right_arm": {"angle": -20}},
        {"left_leg": {"angle": 70}, "right_leg": {"angle": 110}, "left_arm": {"angle": -20}, "right_arm": {"angle": 20}},
        {"left_leg": {"angle": 90}, "right_leg": {"angle": 90}, "left_arm": {"angle": 0}, "right_arm": {"angle": 0}},
    ], loop=True))

    return rig


def create_minimal_rig() -> CharacterRig:
    """Create a minimal stick figure rig."""
    rig = CharacterRig("minimal", "Minimal")
    rig.description = "Simple stick figure for quick animations"

    bones = [
        Bone("root", None, [0, 0], 0, 0),
        Bone("spine", "root", [0, -20], 80, -90),
        Bone("head", "spine", [0, -100], 20, -90),
        Bone("left_arm", "spine", [-15, -80], 50, -30),
        Bone("right_arm", "spine", [15, -80], 50, 30),
        Bone("left_leg", "root", [-10, 50], 60, 90),
        Bone("right_leg", "root", [10, 50], 60, 90),
    ]
    for bone in bones:
        rig.add_bone(bone)

    sprites = [
        Sprite("head", "head", "head_circle.png", [0, 0], [0.5, 0.5]),
        Sprite("body", "spine", "body_line.png", [0, -10], [0.5, 0.0]),
        Sprite("left_arm", "left_arm", "arm_line.png", [0, 0], [0.5, 0.0]),
        Sprite("right_arm", "right_arm", "arm_line.png", [0, 0], [0.5, 0.0]),
        Sprite("left_leg", "left_leg", "leg_line.png", [0, 0], [0.5, 0.0]),
        Sprite("right_leg", "right_leg", "leg_line.png", [0, 0], [0.5, 0.0]),
    ]
    for sprite in sprites:
        rig.add_sprite(sprite)

    rig.add_expression(Expression("neutral", {}))
    rig.add_expression(Expression("happy", {}))

    visemes = [
        Viseme("silence", {}),
        Viseme("A", {}),
        Viseme("I", {}),
        Viseme("U", {}),
        Viseme("E", {}),
        Viseme("O", {}),
    ]
    for v in visemes:
        rig.add_viseme(v)

    rig.add_animation(CharacterAnimation("idle", 2.0, [
        {"left_arm": {"angle": -20}, "right_arm": {"angle": 20}},
        {"left_arm": {"angle": -30}, "right_arm": {"angle": 30}},
        {"left_arm": {"angle": -20}, "right_arm": {"angle": 20}},
    ], loop=True))

    return rig