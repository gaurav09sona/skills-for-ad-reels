"""
Advanced 2D Animation Studio - Character Rig Tests
"""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.character import (
    CharacterRig, Bone, Sprite, Expression, Viseme, CharacterAnimation,
    Character, create_professor_rig, create_minimal_rig
)


class TestCharacterRig:
    """Test CharacterRig functionality."""

    def test_create_professor_rig(self):
        """Test professor rig creation."""
        rig = create_professor_rig()
        assert rig.id == "professor"
        assert rig.name == "Professor"
        assert len(rig.bones) > 15
        assert len(rig.sprites) > 20
        assert len(rig.expressions) >= 4
        assert len(rig.visemes) >= 8
        assert len(rig.animations) >= 4
        assert rig.root_bone == "root"

    def test_create_minimal_rig(self):
        """Test minimal rig creation."""
        rig = create_minimal_rig()
        assert rig.id == "minimal"
        assert len(rig.bones) == 7
        assert len(rig.sprites) == 6
        assert len(rig.animations) >= 1

    def test_bone_hierarchy(self):
        """Test bone hierarchy ordering."""
        rig = create_professor_rig()
        hierarchy = rig.get_bone_hierarchy()

        # Root should be first
        assert hierarchy[0] == "root"

        # Parents should come before children
        for bone_name in hierarchy:
            bone = rig.bones[bone_name]
            if bone.parent:
                assert hierarchy.index(bone.parent) < hierarchy.index(bone_name)

    def test_rig_serialization(self):
        """Test rig to_dict and from_dict."""
        rig = create_professor_rig()
        data = rig.to_dict()

        assert data["id"] == "professor"
        assert "bones" in data
        assert "sprites" in data
        assert "expressions" in data
        assert "visemes" in data
        assert "animations" in data

        # Deserialize
        rig2 = CharacterRig.from_dict(data)
        assert rig2.id == rig.id
        assert len(rig2.bones) == len(rig.bones)
        assert len(rig2.sprites) == len(rig.sprites)

    def test_add_bone(self):
        """Test adding bones to rig."""
        rig = CharacterRig("test", "Test")
        bone = Bone("test_bone", "root", [10, 20], 30, 45)
        rig.add_bone(bone)

        assert "test_bone" in rig.bones
        assert rig.bones["test_bone"].parent == "root"
        assert rig.bones["test_bone"].position == [10, 20]

    def test_add_expression(self):
        """Test adding expressions."""
        rig = CharacterRig("test", "Test")
        expr = Expression("test_expr", {"mouth": "mouth_open.png"})
        rig.add_expression(expr)

        assert "test_expr" in rig.expressions
        assert rig.expressions["test_expr"].sprite_overrides["mouth"] == "mouth_open.png"

    def test_add_viseme(self):
        """Test adding visemes."""
        rig = CharacterRig("test", "Test")
        viseme = Viseme("A", {"mouth": "mouth_open.png"})
        rig.add_viseme(viseme)

        assert "A" in rig.visemes
        assert rig.visemes["A"].phoneme == "A"

    def test_add_animation(self):
        """Test adding animations."""
        rig = CharacterRig("test", "Test")
        anim = CharacterAnimation("test_anim", 1.0, [{}], loop=True)
        rig.add_animation(anim)

        assert "test_anim" in rig.animations
        assert rig.animations["test_anim"].loop is True


class TestCharacter:
    """Test Character runtime instance."""

    def setup_method(self):
        """Set up test fixtures."""
        self.rig = create_professor_rig()
        self.char = Character(self.rig)

    def test_character_creation(self):
        """Test character instance creation."""
        assert self.char.rig == self.rig
        assert self.char.current_animation is None
        assert self.char.current_expression == "neutral"

    def test_set_pose(self):
        """Test bone pose overrides."""
        self.char.set_pose("head", position=[10, 20], angle=15)
        assert "head" in self.char.bone_poses
        assert self.char.bone_poses["head"]["position"] == [10, 20]
        assert self.char.bone_poses["head"]["angle"] == 15

    def test_reset_pose(self):
        """Test pose reset."""
        self.char.set_pose("head", position=[10, 20])
        self.char.reset_pose("head")
        assert "head" not in self.char.bone_poses

        self.char.set_pose("head", position=[10, 20])
        self.char.set_pose("neck", angle=30)
        self.char.reset_pose()
        assert len(self.char.bone_poses) == 0

    def test_play_animation(self):
        """Test playing animations."""
        self.char.play_animation("idle", loop=True)
        assert self.char.current_animation == "idle"
        assert self.char.loop_animation is True

        self.char.play_animation("wave", loop=False, speed=1.5)
        assert self.char.current_animation == "wave"
        assert self.char.loop_animation is False
        assert self.char.animation_speed == 1.5

    def test_stop_animation(self):
        """Test stopping animation."""
        self.char.play_animation("idle")
        self.char.stop_animation()
        assert self.char.current_animation is None
        assert self.char.animation_time == 0.0

    def test_update_animation(self):
        """Test animation time update."""
        self.char.play_animation("idle", loop=True)
        initial_time = self.char.animation_time

        self.char.update_animation(0.1)
        assert self.char.animation_time > initial_time

        # Test loop
        self.char.animation_time = 3.9  # Near end of 4s animation
        self.char.update_animation(0.2)
        assert self.char.animation_time < 3.9  # Should wrap around

    def test_invalid_animation(self):
        """Test playing invalid animation raises error."""
        with pytest.raises(ValueError):
            self.char.play_animation("nonexistent")

    def test_set_expression(self):
        """Test setting expressions."""
        self.char.set_expression("happy")
        assert self.char.current_expression == "happy"
        assert self.char.expression_blend == 0.0

    def test_invalid_expression(self):
        """Test invalid expression raises error."""
        with pytest.raises(ValueError):
            self.char.set_expression("nonexistent")

    def test_get_bone_transform(self):
        """Test bone transform calculation."""
        transform = self.char.get_bone_transform("head")
        assert "position" in transform
        assert "angle" in transform
        assert "scale" in transform

        # With pose override
        self.char.set_pose("head", position=[50, 60], angle=30)
        transform = self.char.get_bone_transform("head")
        assert transform["position"] == [50, 60]
        assert transform["angle"] == 30

    def test_get_sprite_for_bone(self):
        """Test sprite lookup with expression/viseme overrides."""
        # Default sprite
        sprite = self.char.get_sprite_for_bone("head")
        assert sprite is not None

        # With expression override
        self.char.current_expression = "happy"
        self.char.expression_blend = 1.0
        sprite = self.char.get_sprite_for_bone("head")
        assert sprite == "face_happy.png"

    def test_lip_sync_queue(self):
        """Test lip-sync queue generation."""
        queue = self.char.animate_lip_sync(text="Hello world")
        assert len(queue) > 0
        assert all("viseme" in item for item in queue)
        assert all("start_time" in item for item in queue)
        assert all("duration" in item for item in queue)

    def test_character_serialization(self):
        """Test character state serialization."""
        self.char.play_animation("idle")
        self.char.set_expression("happy")
        self.char.set_pose("head", angle=15)

        data = self.char.to_dict()
        assert data["rig_id"] == "professor"
        assert data["current_animation"] == "idle"
        assert data["current_expression"] == "happy"
        assert "head" in data["bone_poses"]


class TestBone:
    """Test Bone dataclass."""

    def test_bone_creation(self):
        """Test bone creation with defaults."""
        bone = Bone("test", "parent", [1, 2], 10, 30)
        assert bone.name == "test"
        assert bone.parent == "parent"
        assert bone.position == [1, 2]
        assert bone.length == 10
        assert bone.angle == 30
        assert bone.scale == 1.0
        assert bone.constraints == {}
        assert bone.ik_target is None


class TestSprite:
    """Test Sprite dataclass."""

    def test_sprite_creation(self):
        """Test sprite creation."""
        sprite = Sprite("test", "bone", "image.png", [5, 5], [0.5, 0.5])
        assert sprite.name == "test"
        assert sprite.bone == "bone"
        assert sprite.image_path == "image.png"
        assert sprite.offset == [5, 5]
        assert sprite.pivot == [0.5, 0.5]
        assert sprite.z_offset == 0


class TestExpression:
    """Test Expression dataclass."""

    def test_expression_creation(self):
        """Test expression creation."""
        expr = Expression("test", {"a": "b"}, 0.5)
        assert expr.name == "test"
        assert expr.sprite_overrides == {"a": "b"}
        assert expr.blend_time == 0.5


class TestViseme:
    """Test Viseme dataclass."""

    def test_viseme_creation(self):
        """Test viseme creation."""
        viseme = Viseme("A", {"mouth": "open.png"}, 0.2)
        assert viseme.phoneme == "A"
        assert viseme.sprite_overrides == {"mouth": "open.png"}
        assert viseme.duration == 0.2


class TestCharacterAnimation:
    """Test CharacterAnimation dataclass."""

    def test_animation_creation(self):
        """Test animation creation."""
        anim = CharacterAnimation("test", 2.0, [{"bone": {"angle": 10}}], loop=True, speed=1.5)
        assert anim.name == "test"
        assert anim.duration == 2.0
        assert len(anim.frames) == 1
        assert anim.loop is True
        assert anim.speed == 1.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])