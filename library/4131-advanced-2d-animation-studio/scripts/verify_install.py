#!/usr/bin/env python3
"""
Advanced 2D Animation Studio - Installation Verification
"""

import sys
import subprocess
import importlib
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} (requires 3.8+)")
        return False


def check_dependency(name: str, import_name: str = None, version_attr: str = "__version__") -> bool:
    """Check if a Python package is installed."""
    import_name = import_name or name
    try:
        module = importlib.import_module(import_name)
        version = getattr(module, version_attr, "unknown")
        print(f"✓ {name} {version}")
        return True
    except ImportError:
        print(f"✗ {name} (not installed)")
        return False


def check_ffmpeg() -> bool:
    """Check if FFmpeg is available."""
    candidates = ["ffmpeg", "ffmpeg.exe"]
    for candidate in candidates:
        try:
            result = subprocess.run([candidate, "-version"], capture_output=True, timeout=5)
            if result.returncode == 0:
                # Extract version
                output = result.stdout.decode() if isinstance(result.stdout, bytes) else result.stdout
                version_line = output.split('\n')[0]
                print(f"✓ FFmpeg ({version_line})")
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    print("✗ FFmpeg (not found in PATH)")
    return False


def check_directory_structure(base_path: Path) -> bool:
    """Check if required directories exist."""
    required_dirs = [
        "scripts",
        "templates/explainer",
        "templates/social",
        "templates/product-demo",
        "templates/titles",
        "assets/characters",
        "assets/backgrounds",
        "assets/audio",
        "config",
        "tests"
    ]

    all_ok = True
    for dir_path in required_dirs:
        full_path = base_path / dir_path
        if full_path.exists() and full_path.is_dir():
            print(f"✓ Directory: {dir_path}")
        else:
            print(f"✗ Directory missing: {dir_path}")
            all_ok = False

    # Check key files
    key_files = [
        "config/config.yaml",
        "requirements.txt",
        "SKILL.md",
        "scripts/__init__.py",
        "scripts/animation_studio.py",
        "scripts/scene.py",
        "scripts/character.py",
        "scripts/project.py",
        "scripts/renderer.py",
        "scripts/templates.py",
        "scripts/audio.py",
        "scripts/cli.py"
    ]

    for file_path in key_files:
        full_path = base_path / file_path
        if full_path.exists() and full_path.is_file():
            print(f"✓ File: {file_path}")
        else:
            print(f"✗ File missing: {file_path}")
            all_ok = False

    return all_ok


def check_templates(base_path: Path) -> bool:
    """Check if default templates exist."""
    template_files = [
        "templates/explainer/whiteboard.json",
        "templates/explainer/character-driven.json",
        "templates/explainer/kinetic-text.json",
        "templates/social/tiktok.json",
        "templates/social/instagram-reel.json",
        "templates/social/youtube-shorts.json",
        "templates/product-demo/tech-product.json",
        "templates/titles/cinematic-glitch.json",
        "templates/titles/minimalist-reveal.json"
    ]

    all_ok = True
    for template in template_files:
        full_path = base_path / template
        if full_path.exists():
            print(f"✓ Template: {template}")
        else:
            print(f"✗ Template missing: {template}")
            all_ok = False

    return all_ok


def test_basic_imports() -> bool:
    """Test basic module imports."""
    try:
        # Add to path
        base_path = Path(__file__).parent.parent
        sys.path.insert(0, str(base_path))

        from scripts.animation_studio import AnimationStudio
        from scripts.scene import Scene, Layer, LayerType
        from scripts.character import Character, CharacterRig, create_professor_rig
        from scripts.project import AnimationProject
        from scripts.templates import TemplateManager
        from scripts.audio import AudioManager

        print("✓ All core modules import successfully")
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False


def test_studio_initialization() -> bool:
    """Test studio initialization."""
    try:
        base_path = Path(__file__).parent.parent
        config_path = base_path / "config" / "config.yaml"

        studio = AnimationStudio(config_path=str(config_path), base_path=str(base_path))

        # Test config loading
        assert studio.config is not None
        assert "defaults" in studio.config.__dict__
        assert "export_profiles" in studio.config.__dict__

        # Test template manager
        templates = studio.list_templates()
        assert len(templates) > 0

        # Test character listing
        characters = studio.list_characters()
        # May be empty if no rigs created yet

        print("✓ Studio initialization successful")
        return True
    except Exception as e:
        print(f"✗ Studio initialization error: {e}")
        return False


def test_project_creation() -> bool:
    """Test project creation and serialization."""
    try:
        base_path = Path(__file__).parent.parent
        sys.path.insert(0, str(base_path))

        from scripts.animation_studio import AnimationStudio
        from scripts.project import AnimationProject
        from scripts.scene import Scene

        studio = AnimationStudio(base_path=str(base_path))
        project = studio.new_project(title="Test Project", duration=30)

        # Add a scene
        scene = Scene("Test Scene", duration=10)
        scene.add_text("Hello World", position=[960, 540], size=48)
        project.add_scene(scene)

        # Test serialization
        json_str = project.to_json()
        assert "Test Project" in json_str
        assert "Test Scene" in json_str

        # Test deserialization
        project2 = AnimationProject.from_json(json_str)
        assert project2.title == "Test Project"
        assert len(project2.scenes) == 1

        print("✓ Project creation and serialization works")
        return True
    except Exception as e:
        print(f"✗ Project test error: {e}")
        return False


def test_character_rig() -> bool:
    """Test character rig creation."""
    try:
        from scripts.character import create_professor_rig, create_minimal_rig, Character

        prof = create_professor_rig()
        assert prof.id == "professor"
        assert len(prof.bones) > 0
        assert len(prof.sprites) > 0
        assert len(prof.expressions) > 0
        assert len(prof.visemes) > 0
        assert len(prof.animations) > 0

        minimal = create_minimal_rig()
        assert minimal.id == "minimal"

        # Test character instance
        char = Character(prof)
        char.play_animation("idle")
        assert char.current_animation == "idle"

        print("✓ Character rig creation works")
        return True
    except Exception as e:
        print(f"✗ Character rig error: {e}")
        return False


def test_scene_operations() -> bool:
    """Test scene operations."""
    try:
        from scripts.scene import Scene, LayerType, Animation, AnimationType

        scene = Scene("Test", duration=10)

        # Add various layer types
        bg = scene.add_background("bg.png")
        assert bg.type == LayerType.BACKGROUND

        char = scene.add_character("professor")
        assert char.type == LayerType.CHARACTER

        text = scene.add_text("Hello", position=[100, 100])
        assert text.type == LayerType.TEXT

        img = scene.add_image("img.png")
        assert img.type == LayerType.IMAGE

        shape = scene.add_shape("rectangle", size=[100, 50])
        assert shape.type == LayerType.SHAPE

        # Test animation
        anim = Animation(type=AnimationType.FADE_IN, duration=1.0)
        text2 = scene.add_text("Animated", animation=anim)
        assert text2.animation is not None

        # Test serialization
        data = scene.to_dict()
        assert data["name"] == "Test"
        assert len(data["layers"]) == 6

        # Test deserialization
        scene2 = Scene.from_dict(data)
        assert scene2.name == "Test"
        assert len(scene2.layers) == 6

        print("✓ Scene operations work")
        return True
    except Exception as e:
        print(f"✗ Scene test error: {e}")
        return False


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("Advanced 2D Animation Studio - Installation Verification")
    print("=" * 60)

    base_path = Path(__file__).parent.parent
    all_passed = True

    print("\n1. Python Version")
    print("-" * 20)
    all_passed &= check_python_version()

    print("\n2. Python Dependencies")
    print("-" * 20)
    deps = [
        ("manim", "manim"),
        ("moviepy", "moviepy"),
        ("opencv-python", "cv2"),
        ("Pillow", "PIL"),
        ("pydub", "pydub"),
        ("pyttsx3", "pyttsx3"),
        ("numpy", "numpy"),
        ("scipy", "scipy"),
        ("pyyaml", "yaml"),
        ("tqdm", "tqdm"),
        ("gtts", "gtts"),
    ]
    for name, import_name in deps:
        all_passed &= check_dependency(name, import_name)

    print("\n3. FFmpeg")
    print("-" * 20)
    all_passed &= check_ffmpeg()

    print("\n4. Directory Structure")
    print("-" * 20)
    all_passed &= check_directory_structure(base_path)

    print("\n5. Templates")
    print("-" * 20)
    all_passed &= check_templates(base_path)

    print("\n6. Module Imports")
    print("-" * 20)
    all_passed &= test_basic_imports()

    print("\n7. Studio Initialization")
    print("-" * 20)
    all_passed &= test_studio_initialization()

    print("\n8. Project Creation")
    print("-" * 20)
    all_passed &= test_project_creation()

    print("\n9. Character Rig")
    print("-" * 20)
    all_passed &= test_character_rig()

    print("\n10. Scene Operations")
    print("-" * 20)
    all_passed &= test_scene_operations()

    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL CHECKS PASSED - Installation verified successfully!")
        return 0
    else:
        print("✗ SOME CHECKS FAILED - Please review errors above")
        return 1


if __name__ == "__main__":
    sys.exit(main())