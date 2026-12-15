"""
Advanced 2D Animation Studio - CLI Entry Point
"""

import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.animation_studio import AnimationStudio
from scripts.project import AnimationProject
from scripts.templates import TemplateManager
from scripts.character import create_professor_rig, create_minimal_rig


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="anim8",
        description="Advanced 2D Animation Studio - Create professional animated videos"
    )
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # create-explainer
    explainer_parser = subparsers.add_parser("create-explainer", help="Create explainer video")
    explainer_parser.add_argument("--topic", required=True, help="Topic or script for the explainer")
    explainer_parser.add_argument("--duration", type=int, default=60, help="Duration in seconds")
    explainer_parser.add_argument("--style", choices=["whiteboard", "character", "kinetic-text", "mixed"], default="whiteboard")
    explainer_parser.add_argument("--character", default="professor", help="Character rig to use")
    explainer_parser.add_argument("--output", required=True, help="Output video file")
    explainer_parser.add_argument("--profile", default="youtube-1080p", help="Export profile")
    explainer_parser.add_argument("--quality", choices=["draft", "preview", "high", "ultra"], default="high")

    # create-social
    social_parser = subparsers.add_parser("create-social", help="Create social media video")
    social_parser.add_argument("--text", required=True, help="Content text")
    social_parser.add_argument("--platform", choices=["tiktok", "instagram-reel", "youtube-shorts", "linkedin"], required=True)
    social_parser.add_argument("--style", choices=["kinetic-text", "aesthetic", "fast-facts"], default="kinetic-text")
    social_parser.add_argument("--duration", type=int, default=30, help="Duration in seconds")
    social_parser.add_argument("--trending-palette", choices=["vibrant", "warm", "pastel", "dark-tech"], default="vibrant")
    social_parser.add_argument("--output", required=True, help="Output video file")

    # create-product-demo
    demo_parser = subparsers.add_parser("create-product-demo", help="Create product demo video")
    demo_parser.add_argument("--product-name", required=True, help="Product name")
    demo_parser.add_argument("--features-file", help="JSON file with features")
    demo_parser.add_argument("--screenshots-dir", help="Directory with screenshots")
    demo_parser.add_argument("--style", choices=["tech", "saas", "mobile", "physical"], default="tech")
    demo_parser.add_argument("--output", required=True, help="Output video file")
    demo_parser.add_argument("--profile", default="youtube-1080p", help="Export profile")

    # create-title
    title_parser = subparsers.add_parser("create-title", help="Create title sequence")
    title_parser.add_argument("--title", required=True, help="Main title")
    title_parser.add_argument("--subtitle", help="Subtitle/tagline")
    title_parser.add_argument("--style", choices=["cinematic-glitch", "minimalist", "kinetic", "logo"], default="cinematic-glitch")
    title_parser.add_argument("--duration", type=int, default=5, help="Duration in seconds")
    title_parser.add_argument("--output", required=True, help="Output video file")
    title_parser.add_argument("--profile", default="youtube-1080p", help="Export profile")

    # list-templates
    subparsers.add_parser("list-templates", help="List available templates")

    # list-characters
    subparsers.add_parser("list-characters", help="List available character rigs")

    # list-styles
    subparsers.add_parser("list-styles", help="List available color palettes")

    # preview
    preview_parser = subparsers.add_parser("preview", help="Preview template")
    preview_parser.add_argument("--template", required=True, help="Template ID")

    # render
    render_parser = subparsers.add_parser("render", help="Render project from project.json")
    render_parser.add_argument("--project", required=True, help="Project JSON file")
    render_parser.add_argument("--output", required=True, help="Output video file")
    render_parser.add_argument("--profile", default="youtube-1080p", help="Export profile")
    render_parser.add_argument("--quality", choices=["draft", "preview", "high", "ultra"], default="high")

    # batch-render
    batch_parser = subparsers.add_parser("batch-render", help="Render multiple projects")
    batch_parser.add_argument("--projects-dir", required=True, help="Directory with project JSON files")
    batch_parser.add_argument("--output-dir", required=True, help="Output directory")
    batch_parser.add_argument("--profile", default="youtube-1080p", help="Export profile")
    batch_parser.add_argument("--max-parallel", type=int, default=2, help="Max parallel renders")

    return parser


def cmd_create_explainer(args, studio: AnimationStudio):
    """Create an explainer video."""
    template_map = {
        "whiteboard": "explainer-whiteboard",
        "character": "explainer-character-driven",
        "kinetic-text": "explainer-kinetic-text",
        "mixed": "explainer-mixed-media"
    }

    template = template_map.get(args.style, "explainer-whiteboard")
    project = studio.new_project(template=template, title=args.topic, duration=args.duration)

    # TODO: Parse topic/script and populate scenes
    # For now, use template defaults

    success = studio.render_project(project, args.output, profile=args.profile, quality=args.quality)
    if success:
        print(f"✓ Explainer video created: {args.output}")
    else:
        print(f"✗ Failed to create explainer video")
        sys.exit(1)


def cmd_create_social(args, studio: AnimationStudio):
    """Create a social media video."""
    template_map = {
        ("tiktok", "kinetic-text"): "social-tiktok",
        ("tiktok", "fast-facts"): "social-tiktok-facts",
        ("instagram-reel", "aesthetic"): "social-instagram-reel",
        ("instagram-reel", "kinetic-text"): "social-instagram-reel",
        ("youtube-shorts", "fast-facts"): "social-youtube-shorts",
        ("linkedin", "kinetic-text"): "social-linkedin",
    }

    template = template_map.get((args.platform, args.style), "social-tiktok")
    project = studio.new_project(template=template, title=f"{args.platform} video", duration=args.duration)

    # Apply color palette
    project.settings.color_palette = args.trending_palette

    # TODO: Populate with text content

    success = studio.render_project(project, args.output, profile=args.platform, quality=args.quality)
    if success:
        print(f"✓ Social video created: {args.output}")
    else:
        print(f"✗ Failed to create social video")
        sys.exit(1)


def cmd_create_product_demo(args, studio: AnimationStudio):
    """Create a product demo video."""
    template_map = {
        "tech": "product-demo-tech-product",
        "saas": "product-demo-saas-dashboard",
        "mobile": "product-demo-mobile-app",
        "physical": "product-demo-physical-product"
    }

    template = template_map.get(args.style, "product-demo-tech-product")
    project = studio.new_project(template=template, title=f"{args.product_name} Demo", duration=60)

    # TODO: Load features from file, add screenshots

    success = studio.render_project(project, args.output, profile=args.profile, quality="high")
    if success:
        print(f"✓ Product demo created: {args.output}")
    else:
        print(f"✗ Failed to create product demo")
        sys.exit(1)


def cmd_create_title(args, studio: AnimationStudio):
    """Create a title sequence."""
    template_map = {
        "cinematic-glitch": "titles-cinematic-glitch",
        "minimalist": "titles-minimalist-reveal",
        "kinetic": "titles-kinetic-typography",
        "logo": "titles-logo-animation"
    }

    template = template_map.get(args.style, "titles-cinematic-glitch")
    project = studio.new_project(template=template, title=args.title, duration=args.duration)

    success = studio.render_project(project, args.output, profile=args.profile, quality="high")
    if success:
        print(f"✓ Title sequence created: {args.output}")
    else:
        print(f"✗ Failed to create title sequence")
        sys.exit(1)


def cmd_list_templates(args, studio: AnimationStudio):
    """List all templates."""
    templates = studio.list_templates()
    if not templates:
        print("No templates found.")
        return

    print(f"\n{'ID':<30} {'Name':<30} {'Category':<15} {'Scenes':<8} {'Duration':<10}")
    print("-" * 95)
    for t in templates:
        print(f"{t['id']:<30} {t['name']:<30} {t['category']:<15} {t['scene_count']:<8} {t['duration']}s")


def cmd_list_characters(args, studio: AnimationStudio):
    """List all character rigs."""
    characters = studio.list_characters()
    if not characters:
        print("No character rigs found.")
        return

    print(f"\n{'ID':<20} {'Name':<25} {'Description'}")
    print("-" * 70)
    for c in characters:
        print(f"{c['id']:<20} {c['name']:<25} {c['description'][:40]}")


def cmd_list_styles(args, studio: AnimationStudio):
    """List all color palette styles."""
    styles = studio.list_styles()
    if not styles:
        print("No styles found.")
        return

    print("\nAvailable color palettes:")
    for style in styles:
        print(f"  - {style}")


def cmd_preview(args, studio: AnimationStudio):
    """Preview a template."""
    preview = studio.preview_template(args.template)
    if not preview:
        print(f"Template '{args.template}' not found.")
        sys.exit(1)

    import json
    print(json.dumps(preview, indent=2))


def cmd_render(args, studio: AnimationStudio):
    """Render a project from JSON file."""
    project = studio.load_project(args.project)
    if not project:
        print(f"Failed to load project: {args.project}")
        sys.exit(1)

    success = studio.render_project(project, args.output, profile=args.profile, quality=args.quality)
    if success:
        print(f"✓ Project rendered: {args.output}")
    else:
        print(f"✗ Render failed")
        sys.exit(1)


def cmd_batch_render(args, studio: AnimationStudio):
    """Batch render multiple projects."""
    projects_dir = Path(args.projects_dir)
    project_files = list(projects_dir.glob("*.json"))

    if not project_files:
        print("No project files found.")
        return

    projects = []
    for pf in project_files:
        project = studio.load_project(str(pf))
        if project:
            projects.append(project)

    print(f"Rendering {len(projects)} projects...")
    results = studio.batch_render(projects, args.output_dir, profile=args.profile, max_parallel=args.max_parallel)

    success_count = sum(1 for v in results.values() if v)
    print(f"\nCompleted: {success_count}/{len(projects)} successful")
    for pid, success in results.items():
        status = "✓" if success else "✗"
        print(f"  {status} {pid}")


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Initialize studio
    base_path = Path(__file__).parent.parent
    config_path = base_path / "config" / "config.yaml"
    studio = AnimationStudio(config_path=str(config_path), base_path=str(base_path))

    # Dispatch commands
    command_map = {
        "create-explainer": cmd_create_explainer,
        "create-social": cmd_create_social,
        "create-product-demo": cmd_create_product_demo,
        "create-title": cmd_create_title,
        "list-templates": cmd_list_templates,
        "list-characters": cmd_list_characters,
        "list-styles": cmd_list_styles,
        "preview": cmd_preview,
        "render": cmd_render,
        "batch-render": cmd_batch_render,
    }

    if args.command in command_map:
        command_map[args.command](args, studio)
    else:
        print(f"Unknown command: {args.command}")
        sys.exit(1)


if __name__ == "__main__":
    main()