"""
Advanced 2D Animation Studio - Template Manager
"""

import json
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any


class TemplateManager:
    """
    Manages animation templates for different video types.
    """

    def __init__(self, templates_path: Path, config):
        self.templates_path = Path(templates_path)
        self.config = config
        self._template_cache: Dict[str, Any] = {}
        self._ensure_default_templates()

    def _ensure_default_templates(self):
        """Create default templates if they don't exist."""
        self.templates_path.mkdir(parents=True, exist_ok=True)

        # Create subdirectories
        for subdir in ["explainer", "social", "product-demo", "titles"]:
            (self.templates_path / subdir).mkdir(exist_ok=True)

        # Create default templates
        self._create_default_explainer_templates()
        self._create_default_social_templates()
        self._create_default_product_demo_templates()
        self._create_default_title_templates()

    def _create_default_explainer_templates(self):
        """Create default explainer video templates."""
        templates = {
            "whiteboard.json": {
                "name": "Whiteboard Explainer",
                "description": "Classic whiteboard drawing style with hand animation",
                "category": "explainer",
                "settings": {
                    "resolution": [1920, 1080],
                    "fps": 30,
                    "background_color": "#ffffff",
                    "color_palette": "minimalist"
                },
                "scenes": [
                    {
                        "name": "Hook",
                        "duration": 5,
                        "background_color": "#ffffff",
                        "layers": [
                            {"type": "text", "name": "Question", "content": "Ever wondered how...?", "position": [960, 300], "size": 64, "color": "#2c3e50", "animation": {"type": "typewriter", "duration": 2.0}, "start_time": 0.5}
                        ]
                    },
                    {
                        "name": "Explanation",
                        "duration": 30,
                        "background_color": "#ffffff",
                        "layers": [
                            {"type": "drawing", "name": "Diagram", "asset": "diagram.svg", "position": [480, 540], "animation": {"type": "draw", "duration": 8.0}, "start_time": 1.0},
                            {"type": "character", "name": "Presenter", "asset": "professor", "position": [1500, 800], "properties": {"animation": "explain"}, "start_time": 0.0},
                            {"type": "text", "name": "Key Point 1", "content": "First, we break it down...", "position": [960, 150], "size": 36, "color": "#2c3e50", "animation": {"type": "fade-in", "duration": 1.0}, "start_time": 5.0}
                        ]
                    },
                    {
                        "name": "Conclusion",
                        "duration": 5,
                        "background_color": "#ffffff",
                        "layers": [
                            {"type": "text", "name": "Summary", "content": "And that's how it works!", "position": [960, 540], "size": 48, "color": "#27ae60", "animation": {"type": "zoom-in", "duration": 1.0}, "start_time": 0.5}
                        ]
                    }
                ],
                "transitions": [
                    {"from": "scene-0", "to": "scene-1", "type": "crossfade", "duration": 1.0},
                    {"from": "scene-1", "to": "scene-2", "type": "fade-to-white", "duration": 1.0}
                ]
            },
            "character-driven.json": {
                "name": "Character-Driven Explainer",
                "description": "Animated character guides viewer through the topic",
                "category": "explainer",
                "settings": {
                    "resolution": [1920, 1080],
                    "fps": 30,
                    "background_color": "#1a1a2e",
                    "color_palette": "vibrant"
                },
                "scenes": [
                    {
                        "name": "Introduction",
                        "duration": 8,
                        "background_color": "#1a1a2e",
                        "layers": [
                            {"type": "background", "name": "Office", "asset": "office_bg.png", "position": [0, 0]},
                            {"type": "character", "name": "Guide", "asset": "presenter", "position": [300, 500], "properties": {"animation": "wave"}, "start_time": 0.5},
                            {"type": "text", "name": "Title", "content": "Welcome to the Guide", "position": [960, 150], "size": 56, "color": "#ffffff", "animation": {"type": "slide-down", "duration": 1.0}, "start_time": 1.0}
                        ]
                    },
                    {
                        "name": "Main Content",
                        "duration": 35,
                        "background_color": "#1a1a2e",
                        "layers": [
                            {"type": "background", "name": "Office", "asset": "office_bg.png", "position": [0, 0]},
                            {"type": "character", "name": "Guide", "asset": "presenter", "position": [300, 500], "properties": {"animation": "explain"}, "start_time": 0.0},
                            {"type": "image", "name": "Diagram", "asset": "concept_diagram.png", "position": [1200, 400], "scale": 0.8, "animation": {"type": "zoom-in", "duration": 1.5}, "start_time": 2.0},
                            {"type": "text", "name": "Bullet 1", "content": "• Key concept one", "position": [1200, 700], "size": 28, "color": "#4ecdc4", "animation": {"type": "slide-left", "duration": 0.5}, "start_time": 5.0}
                        ]
                    }
                ],
                "transitions": [
                    {"from": "scene-0", "to": "scene-1", "type": "crossfade", "duration": 1.5}
                ]
            },
            "kinetic-text.json": {
                "name": "Kinetic Typography",
                "description": "Text-focused animation with dynamic typography",
                "category": "explainer",
                "settings": {
                    "resolution": [1920, 1080],
                    "fps": 30,
                    "background_color": "#000000",
                    "color_palette": "dark-tech"
                },
                "scenes": [
                    {
                        "name": "Opening",
                        "duration": 3,
                        "layers": [
                            {"type": "text", "name": "Word 1", "content": "SIMPLE", "position": [960, 400], "size": 120, "color": "#00d4ff", "animation": {"type": "zoom-in", "duration": 0.8}, "start_time": 0.2},
                            {"type": "text", "name": "Word 2", "content": "POWERFUL", "position": [960, 550], "size": 100, "color": "#ff006e", "animation": {"type": "zoom-in", "duration": 0.8}, "start_time": 0.8}
                        ]
                    },
                    {
                        "name": "Explanation",
                        "duration": 20,
                        "layers": [
                            {"type": "text", "name": "Line 1", "content": "Complex ideas", "position": [960, 300], "size": 48, "color": "#ffffff", "animation": {"type": "slide-up", "duration": 0.6}, "start_time": 0.5},
                            {"type": "text", "name": "Line 2", "content": "Made visual", "position": [960, 400], "size": 48, "color": "#00d4ff", "animation": {"type": "slide-up", "duration": 0.6}, "start_time": 1.0},
                            {"type": "text", "name": "Line 3", "content": "Easy to understand", "position": [960, 500], "size": 48, "color": "#ff006e", "animation": {"type": "slide-up", "duration": 0.6}, "start_time": 1.5}
                        ]
                    }
                ]
            }
        }

        for filename, content in templates.items():
            filepath = self.templates_path / "explainer" / filename
            if not filepath.exists():
                with open(filepath, 'w') as f:
                    json.dump(content, f, indent=2)

    def _create_default_social_templates(self):
        """Create default social media templates."""
        templates = {
            "tiktok.json": {
                "name": "TikTok Style",
                "description": "Fast-paced, hook-heavy vertical video for TikTok",
                "category": "social",
                "platform": "tiktok",
                "settings": {
                    "resolution": [1080, 1920],
                    "fps": 30,
                    "background_color": "#000000",
                    "color_palette": "vibrant"
                },
                "scenes": [
                    {
                        "name": "Hook (0-3s)",
                        "duration": 3,
                        "layers": [
                            {"type": "text", "name": "Hook", "content": "STOP SCROLLING!", "position": [540, 300], "size": 72, "color": "#ff6b6b", "animation": {"type": "bounce", "duration": 0.5}, "start_time": 0.1},
                            {"type": "text", "name": "Promise", "content": "This changes everything...", "position": [540, 500], "size": 42, "color": "#ffffff", "animation": {"type": "typewriter", "duration": 1.5}, "start_time": 0.5}
                        ]
                    },
                    {
                        "name": "Value (3-15s)",
                        "duration": 12,
                        "layers": [
                            {"type": "text", "name": "Tip 1", "content": "1. First insight", "position": [540, 400], "size": 36, "color": "#4ecdc4", "animation": {"type": "slide-left", "duration": 0.4}, "start_time": 0.2},
                            {"type": "text", "name": "Tip 2", "content": "2. Second insight", "position": [540, 600], "size": 36, "color": "#ffe66d", "animation": {"type": "slide-left", "duration": 0.4}, "start_time": 3.0},
                            {"type": "text", "name": "Tip 3", "content": "3. Third insight", "position": [540, 800], "size": 36, "color": "#ff6b6b", "animation": {"type": "slide-left", "duration": 0.4}, "start_time": 6.0}
                        ]
                    },
                    {
                        "name": "CTA (15-30s)",
                        "duration": 15,
                        "layers": [
                            {"type": "text", "name": "Follow", "content": "Follow for more!", "position": [540, 960], "size": 48, "color": "#ffffff", "animation": {"type": "pulse", "duration": 1.0}, "start_time": 1.0},
                            {"type": "shape", "name": "Arrow", "shape_type": "triangle", "position": [540, 1200], "size": [60, 60], "color": "#ff6b6b", "animation": {"type": "bounce", "duration": 1.0}, "start_time": 2.0}
                        ]
                    }
                ],
                "export_profile": "tiktok"
            },
            "instagram-reel.json": {
                "name": "Instagram Reel",
                "description": "Aesthetic, music-synced vertical video for Instagram",
                "category": "social",
                "platform": "instagram",
                "settings": {
                    "resolution": [1080, 1920],
                    "fps": 30,
                    "background_color": "#fdf6e3",
                    "color_palette": "warm"
                },
                "scenes": [
                    {
                        "name": "Visual Hook",
                        "duration": 2,
                        "layers": [
                            {"type": "image", "name": "Aesthetic", "asset": "aesthetic_photo.jpg", "position": [0, 0], "scale": 1.5, "animation": {"type": "zoom-in", "duration": 2.0}},
                            {"type": "text", "name": "Overlay", "content": "POV: You're learning something new", "position": [540, 1500], "size": 32, "color": "#3d2b1f", "animation": {"type": "fade-in", "duration": 1.0}, "start_time": 0.5}
                        ]
                    },
                    {
                        "name": "Content",
                        "duration": 10,
                        "layers": [
                            {"type": "text", "name": "Step 1", "content": "Step 1: Observe", "position": [540, 400], "size": 40, "color": "#c97b4a", "animation": {"type": "slide-up", "duration": 0.5}, "start_time": 0.0},
                            {"type": "text", "name": "Step 2", "content": "Step 2: Analyze", "position": [540, 700], "size": 40, "color": "#c97b4a", "animation": {"type": "slide-up", "duration": 0.5}, "start_time": 3.0},
                            {"type": "text", "name": "Step 3", "content": "Step 3: Apply", "position": [540, 1000], "size": 40, "color": "#c97b4a", "animation": {"type": "slide-up", "duration": 0.5}, "start_time": 6.0}
                        ]
                    }
                ],
                "export_profile": "instagram-reel"
            },
            "youtube-shorts.json": {
                "name": "YouTube Shorts",
                "description": "Retention-optimized vertical video for YouTube Shorts",
                "category": "social",
                "platform": "youtube",
                "settings": {
                    "resolution": [1080, 1920],
                    "fps": 30,
                    "background_color": "#0f0f0f",
                    "color_palette": "dark-tech"
                },
                "scenes": [
                    {
                        "name": "Immediate Hook",
                        "duration": 2,
                        "layers": [
                            {"type": "text", "name": "Big Number", "content": "97%", "position": [540, 600], "size": 140, "color": "#00d4ff", "animation": {"type": "zoom-in", "duration": 0.5}, "start_time": 0.0},
                            {"type": "text", "name": "Context", "content": "of people don't know this...", "position": [540, 900], "size": 36, "color": "#ffffff", "animation": {"type": "fade-in", "duration": 1.0}, "start_time": 0.5}
                        ]
                    },
                    {
                        "name": "Rapid Value",
                        "duration": 13,
                        "layers": [
                            {"type": "text", "name": "Fact 1", "content": "→ The brain processes images 60,000x faster than text", "position": [540, 400], "size": 28, "color": "#ffffff", "animation": {"type": "slide-left", "duration": 0.3}, "start_time": 0.0},
                            {"type": "text", "name": "Fact 2", "content": "→ Visual learning increases retention by 42%", "position": [540, 600], "size": 28, "color": "#00d4ff", "animation": {"type": "slide-left", "duration": 0.3}, "start_time": 3.0},
                            {"type": "text", "name": "Fact 3", "content": "→ 65% of people are visual learners", "position": [540, 800], "size": 28, "color": "#ff006e", "animation": {"type": "slide-left", "duration": 0.3}, "start_time": 6.0}
                        ]
                    },
                    {
                        "name": "Subscribe CTA",
                        "duration": 5,
                        "layers": [
                            {"type": "shape", "name": "Button", "shape_type": "rounded_rect", "position": [290, 1500], "size": [500, 80], "color": "#ff006e"},
                            {"type": "text", "name": "Sub Text", "content": "SUBSCRIBE", "position": [540, 1540], "size": 40, "color": "#ffffff"}
                        ]
                    }
                ],
                "export_profile": "tiktok"
            }
        }

        for filename, content in templates.items():
            filepath = self.templates_path / "social" / filename
            if not filepath.exists():
                with open(filepath, 'w') as f:
                    json.dump(content, f, indent=2)

    def _create_default_product_demo_templates(self):
        """Create default product demo templates."""
        templates = {
            "tech-product.json": {
                "name": "Tech Product Demo",
                "description": "Clean, feature-focused product demonstration",
                "category": "product-demo",
                "settings": {
                    "resolution": [1920, 1080],
                    "fps": 30,
                    "background_color": "#0a0a0f",
                    "color_palette": "dark-tech"
                },
                "scenes": [
                    {
                        "name": "Product Reveal",
                        "duration": 5,
                        "layers": [
                            {"type": "background", "name": "Gradient", "asset": "tech_gradient.png", "position": [0, 0]},
                            {"type": "image", "name": "Product", "asset": "product_hero.png", "position": [960, 540], "animation": {"type": "zoom-in", "duration": 2.0}, "start_time": 0.5},
                            {"type": "text", "name": "Name", "content": "ProductName", "position": [960, 200], "size": 72, "color": "#00d4ff", "animation": {"type": "slide-down", "duration": 1.0}, "start_time": 1.0},
                            {"type": "text", "name": "Tagline", "content": "The future of productivity", "position": [960, 900], "size": 32, "color": "#ffffff", "animation": {"type": "fade-in", "duration": 1.5}, "start_time": 2.0}
                        ]
                    },
                    {
                        "name": "Feature 1",
                        "duration": 10,
                        "layers": [
                            {"type": "background", "name": "Gradient", "asset": "tech_gradient.png", "position": [0, 0]},
                            {"type": "video", "name": "Screen Recording", "asset": "feature1_demo.mp4", "position": [960, 540], "scale": 0.9, "start_time": 0.5},
                            {"type": "text", "name": "Feature Title", "content": "Lightning Fast Search", "position": [960, 150], "size": 48, "color": "#00d4ff", "animation": {"type": "slide-down", "duration": 0.5}, "start_time": 0.5},
                            {"type": "text", "name": "Description", "content": "Find anything in milliseconds", "position": [960, 900], "size": 28, "color": "#cccccc", "animation": {"type": "fade-in", "duration": 1.0}, "start_time": 2.0}
                        ]
                    }
                ],
                "export_profile": "youtube-1080p"
            }
        }

        for filename, content in templates.items():
            filepath = self.templates_path / "product-demo" / filename
            if not filepath.exists():
                with open(filepath, 'w') as f:
                    json.dump(content, f, indent=2)

    def _create_default_title_templates(self):
        """Create default title sequence templates."""
        templates = {
            "cinematic-glitch.json": {
                "name": "Cinematic Glitch Intro",
                "description": "Film-style glitch effect title sequence",
                "category": "titles",
                "settings": {
                    "resolution": [1920, 1080],
                    "fps": 30,
                    "background_color": "#000000",
                    "color_palette": "dark-tech"
                },
                "scenes": [
                    {
                        "name": "Glitch Build",
                        "duration": 5,
                        "layers": [
                            {"type": "text", "name": "Glitch 1", "content": "PRDJOURNY", "position": [960, 540], "size": 120, "color": "#00d4ff", "animation": {"type": "glitch", "duration": 0.5}, "start_time": 0.0},
                            {"type": "text", "name": "Glitch 2", "content": "PRDJOURNY", "position": [962, 542], "size": 120, "color": "#ff006e", "animation": {"type": "glitch", "duration": 0.5}, "start_time": 0.1},
                            {"type": "text", "name": "Final", "content": "PRDJOURNY", "position": [960, 540], "size": 120, "color": "#ffffff", "animation": {"type": "zoom-in", "duration": 1.0}, "start_time": 1.0},
                            {"type": "text", "name": "Subtitle", "content": "Business Insights", "position": [960, 700], "size": 36, "color": "#00d4ff", "animation": {"type": "slide-up", "duration": 1.0}, "start_time": 2.0}
                        ]
                    }
                ],
                "export_profile": "youtube-1080p"
            },
            "minimalist-reveal.json": {
                "name": "Minimalist Reveal",
                "description": "Clean, elegant text reveal animation",
                "category": "titles",
                "settings": {
                    "resolution": [1920, 1080],
                    "fps": 30,
                    "background_color": "#ffffff",
                    "color_palette": "minimalist"
                },
                "scenes": [
                    {
                        "name": "Line Draw",
                        "duration": 3,
                        "layers": [
                            {"type": "shape", "name": "Line", "shape_type": "line", "position": [480, 540], "size": [1000, 2], "color": "#000000", "animation": {"type": "draw", "duration": 1.5}, "start_time": 0.0},
                            {"type": "text", "name": "Title", "content": "MINIMAL", "position": [960, 480], "size": 80, "color": "#000000", "animation": {"type": "fade-in", "duration": 1.0}, "start_time": 1.5}
                        ]
                    },
                    {
                        "name": "Subtitle",
                        "duration": 3,
                        "layers": [
                            {"type": "shape", "name": "Line", "shape_type": "line", "position": [480, 540], "size": [1000, 2], "color": "#000000"},
                            {"type": "text", "name": "Title", "content": "MINIMAL", "position": [960, 480], "size": 80, "color": "#000000"},
                            {"type": "text", "name": "Subtitle", "content": "Design Studio", "position": [960, 620], "size": 28, "color": "#666666", "animation": {"type": "slide-up", "duration": 1.0}, "start_time": 0.5}
                        ]
                    }
                ],
                "export_profile": "presentation"
            }
        }

        for filename, content in templates.items():
            filepath = self.templates_path / "titles" / filename
            if not filepath.exists():
                with open(filepath, 'w') as f:
                    json.dump(content, f, indent=2)

    def list_templates(self) -> List[Dict[str, Any]]:
        """List all available templates with metadata."""
        templates = []

        for category_dir in self.templates_path.iterdir():
            if category_dir.is_dir():
                for template_file in category_dir.glob("*.json"):
                    try:
                        with open(template_file, 'r') as f:
                            data = json.load(f)
                        templates.append({
                            "id": template_file.stem,
                            "name": data.get("name", template_file.stem),
                            "description": data.get("description", ""),
                            "category": data.get("category", category_dir.name),
                            "platform": data.get("platform"),
                            "export_profile": data.get("export_profile"),
                            "duration": sum(s.get("duration", 0) for s in data.get("scenes", [])),
                            "scene_count": len(data.get("scenes", []))
                        })
                    except Exception:
                        continue

        return templates

    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Get a template by ID."""
        for category_dir in self.templates_path.iterdir():
            if category_dir.is_dir():
                template_file = category_dir / f"{template_id}.json"
                if template_file.exists():
                    try:
                        with open(template_file, 'r') as f:
                            return json.load(f)
                    except Exception:
                        return None
        return None

    def save_template(self, template_id: str, category: str, data: Dict[str, Any]) -> bool:
        """Save a custom template."""
        category_dir = self.templates_path / category
        category_dir.mkdir(exist_ok=True)
        template_file = category_dir / f"{template_id}.json"
        try:
            with open(template_file, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception:
            return False