#!/usr/bin/env python3
"""
Analyze product demo videos using Gemini 3 Pro's video understanding.
Outputs structured build instructions for creating Claude Code skills.

Supports:
- Local video files (.mp4, .mov, etc.)
- Local/remote GIFs (.gif)
- Direct video URLs (video.twimg.com, cloudfront, etc.)
- Tweet URLs (extracts video via yt-dlp if available)
"""

import sys
import os
import json
import time
import tempfile
import subprocess
import urllib.request
import re
from pathlib import Path

try:
    from google import genai
    from google.genai import types
except ImportError:
    print("ERROR: google-genai package not installed. Run: pip install google-genai", file=sys.stderr)
    sys.exit(1)

ANALYSIS_PROMPT = """You are analyzing a product demo video to extract build instructions.

Watch this video carefully and extract:

1. **Product Overview**
   - What is this product/tool?
   - What problem does it solve?
   - Who is the target user?

2. **Core Functionality**
   - List each distinct feature shown
   - For each feature: what it does, how it's triggered, what output it produces

3. **Workflow Steps**
   - Number each step shown in the demo
   - Include: user action → system response → result
   - Note any conditional branches or decision points

4. **UI/UX Patterns**
   - Key interface elements (buttons, forms, displays)
   - Interaction patterns (click, drag, type, etc.)
   - Visual feedback mechanisms

5. **Data Flow**
   - What inputs does it accept?
   - What processing happens?
   - What outputs does it produce?

6. **Technical Indicators**
   - Any visible APIs, endpoints, or integrations
   - File formats handled
   - Technologies mentioned or visible

Output as JSON with this structure:
{
  "product_name": "Name of the product",
  "product_description": "One paragraph description",
  "target_user": "Who would use this",
  "features": [
    {
      "name": "Feature name",
      "description": "What it does",
      "trigger": "How user activates it",
      "output": "What it produces"
    }
  ],
  "workflow": [
    {
      "step": 1,
      "action": "User does X",
      "response": "System does Y",
      "result": "User sees Z"
    }
  ],
  "ui_elements": ["element1", "element2"],
  "inputs": ["input type 1", "input type 2"],
  "outputs": ["output type 1", "output type 2"],
  "technical_notes": ["Any APIs, integrations, or tech details observed"],
  "skill_instructions": "Detailed markdown instructions for Claude to replicate this product's core functionality as a skill. Include specific steps, tools to use, and expected outputs."
}

Be thorough - the goal is to give Claude enough detail to build something similar."""


MICROINTERACTION_PROMPT = """You are a senior motion designer reverse-engineering a UI micro-interaction for EXACT 1:1 recreation.

Watch this animation frame-by-frame. Your job is to extract EVERY detail needed to perfectly recreate this interaction in code.

## VISUAL SPECIFICATIONS (be precise)

### 1. Container & Layout
- Exact dimensions (width x height in pixels, estimate from video)
- Border radius (px or %)
- Background color (exact hex, e.g. #FFFFFF)
- Box shadow (x-offset, y-offset, blur, spread, color with alpha)
- Padding/margins between elements
- How elements are positioned relative to each other

### 2. Typography
- Font family (or closest system font match)
- Font sizes (px)
- Font weights (400, 500, 600, 700, etc.)
- Letter spacing
- Line height
- Text colors for each state (hex codes)

### 3. Colors (extract EXACT hex codes)
- Background colors (default, hover, active states)
- Text colors (each state)
- Icon colors (each state)
- Accent/highlight colors
- Shadow colors with alpha values

### 4. Icons & Graphics
- Describe the icon style (outline, filled, 3D, emoji)
- Icon dimensions
- If 3D: describe the rotation axes, perspective, lighting
- If animated: describe the transformation (rotate, scale, translate)

## ANIMATION SPECIFICATIONS (this is critical)

### 5. Animation Timeline
For EACH animated property, specify:
- Property being animated (transform, opacity, color, etc.)
- Start value → End value
- Duration in milliseconds
- Delay (if any) in milliseconds
- Easing curve (use CSS keywords or cubic-bezier values)
  - Examples: ease-out, ease-in-out, cubic-bezier(0.34, 1.56, 0.64, 1)
  - For bouncy/springy: estimate overshoot amount

### 6. Animation Sequence
- What happens first, second, third?
- Which animations run in parallel vs sequential?
- Total duration of the full interaction

### 7. State Transitions
For EACH state change (e.g., default → hover → active → completed):
- List every property that changes
- Specify the transition for each property

## OUTPUT FORMAT

```json
{
  "component_name": "string",
  "description": "One sentence describing the interaction",

  "container": {
    "width": "px or auto",
    "height": "px or auto",
    "border_radius": "px",
    "background": "#hex",
    "box_shadow": "x y blur spread rgba()",
    "padding": "top right bottom left",
    "display": "flex",
    "gap": "px between children"
  },

  "elements": [
    {
      "name": "element identifier",
      "type": "icon|text|container|divider",
      "styles": {
        "property": "value"
      },
      "states": {
        "default": { "property": "value" },
        "hover": { "property": "value" },
        "active": { "property": "value" }
      }
    }
  ],

  "animations": [
    {
      "name": "animation identifier",
      "trigger": "click|hover|load",
      "sequence": [
        {
          "target": "element name",
          "property": "CSS property",
          "from": "start value",
          "to": "end value",
          "duration_ms": 300,
          "delay_ms": 0,
          "easing": "cubic-bezier(0.25, 0.1, 0.25, 1)"
        }
      ]
    }
  ],

  "interaction_flow": [
    {
      "step": 1,
      "trigger": "user action",
      "animations_triggered": ["animation names"],
      "state_changes": ["element:from_state->to_state"]
    }
  ],

  "css_keyframes": {
    "keyframe_name": "@keyframes code if needed"
  },

  "implementation_notes": [
    "Specific tips for achieving the exact feel"
  ]
}
```

## DELIGHT DETAILS (often missed, critical for premium feel)

These subtle effects separate "good enough" from "premium". LOOK CAREFULLY for each one:

### Ring & Border Animations (LOOK CAREFULLY - often subtle)
- Circular rings/circles that DRAW AROUND buttons (like a progress indicator completing)
- SVG circle stroke animations (stroke-dasharray going from 0 to full circumference)
- Border that "fills in" around an element clockwise or counter-clockwise
- Expanding ring that grows outward from button edge
- Glowing halos or outlines that pulse
- Spinning loader rings around icons
- Check marks that draw themselves with stroke animation
- ANY circular or curved line that animates around a button/icon

### Pulse & Glow Effects
- Scale pulses (element briefly grows then shrinks)
- Opacity pulses (brief flash brighter)
- Box-shadow pulses (shadow expands then contracts)
- Background color flashes
- Radial gradient glows emanating from center

### Text Effects
- Shine/shimmer/highlight passing through text (gradient wipe left-to-right)
- Character-by-character reveal with staggered timing
- Blur-to-sharp focus transitions
- Color sweep effects (gray → black sweeping across)
- Typewriter effects
- Scramble/decrypt effects (random chars → real chars)

### Motion & Physics
- Overshoot/bounce on arrival (goes past target, springs back)
- Elastic/rubber-band effects
- Momentum and deceleration
- Parallax (elements move at different speeds)
- Motion blur during fast movements

### Particles & Decorative
- Confetti bursts
- Sparkles or stars
- Floating particles
- Trail effects behind moving elements
- Emoji explosions

### Layered Timing
- What animations happen SIMULTANEOUSLY vs sequentially?
- Do multiple effects overlap? (e.g., icon flips WHILE text shines WHILE ring expands)
- Staggered animations (each item animates with slight delay)

### The "One More Thing" Check
For EACH state change, ask yourself:
"Is there ANY visual change I haven't described yet?"

Go through this checklist for EVERY state transition:
- [ ] Does the BACKGROUND change? (color, gradient, blur)
- [ ] Does the BORDER change? (color, width, radius, animation)
- [ ] Is there a CIRCULAR RING that draws/animates around the element?
- [ ] Is there a GLOW or SHADOW change?
- [ ] Is there a SCALE change? (grow, shrink, bounce)
- [ ] Is there ROTATION? (2D or 3D)
- [ ] Is there a TEXT effect? (color, shimmer, reveal)
- [ ] Are there PARTICLES or decorative elements?
- [ ] Does anything DRAW ITSELF? (stroke animation, line appearing)

SPECIFICALLY CHECK:
- When a button shows "success" (checkmark, etc), is there a ring/circle that draws around it?
- Look at the EDGE/PERIMETER of buttons - does a line/stroke animate around them?
- Is there a circular progress indicator that completes when the action succeeds?

FRAME-BY-FRAME: Pause on the success state. Is there ANYTHING around the button that wasn't there before? Any green circle, any border animation, any ring?

IMPORTANT:
- Estimate pixel values by comparing to standard UI sizes (buttons are usually 32-48px tall)
- For colors, pick the closest hex value you can identify
- For easing, describe the feel (snappy, bouncy, smooth) AND estimate the cubic-bezier
- Note any details that make this feel "premium" vs generic
- If there's a 3D effect, describe the perspective and transform-style needed
- DESCRIBE EVERY VISUAL EFFECT no matter how subtle"""


def is_url(path: str) -> bool:
    """Check if path is a URL."""
    return path.startswith('http://') or path.startswith('https://')


def is_tweet_url(url: str) -> bool:
    """Check if URL is a Twitter/X tweet."""
    return bool(re.match(r'https?://(twitter\.com|x\.com)/\w+/status/\d+', url))


def is_youtube_url(url: str) -> bool:
    """Check if URL is a YouTube video."""
    return bool(re.match(r'https?://(www\.)?(youtube\.com/watch\?v=|youtu\.be/)', url))


def is_direct_media_url(url: str) -> bool:
    """Check if URL is a direct video/gif file."""
    media_domains = ['video.twimg.com', 'pbs.twimg.com', 'cloudfront.net', 'imgur.com', 'giphy.com']
    media_extensions = ['.mp4', '.mov', '.webm', '.avi', '.gif']

    for domain in media_domains:
        if domain in url:
            return True
    for ext in media_extensions:
        if ext in url.split('?')[0].lower():  # Handle query params
            return True
    return False


def download_media(url: str, temp_dir: str) -> str:
    """Download video/gif from URL to temp file."""
    print(f"Downloading media from URL...", file=sys.stderr)

    # Determine extension from URL (strip query params)
    clean_url = url.split('?')[0].lower()
    ext = '.mp4'
    for e in ['.mp4', '.mov', '.webm', '.avi', '.gif']:
        if clean_url.endswith(e):
            ext = e
            break

    temp_path = os.path.join(temp_dir, f"media{ext}")

    # Download with urllib
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    })

    with urllib.request.urlopen(req) as response:
        with open(temp_path, 'wb') as f:
            f.write(response.read())

    print(f"Downloaded to temp file.", file=sys.stderr)
    return temp_path


def download_tweet_video(tweet_url: str, temp_dir: str) -> str:
    """Download video from tweet using yt-dlp."""
    print(f"Extracting video from tweet...", file=sys.stderr)

    temp_path = os.path.join(temp_dir, "video.mp4")

    # Try yt-dlp first
    try:
        result = subprocess.run(
            ['yt-dlp', '-o', temp_path, tweet_url],
            capture_output=True,
            text=True
        )
        if result.returncode == 0 and os.path.exists(temp_path):
            print(f"Downloaded via yt-dlp.", file=sys.stderr)
            return temp_path
    except FileNotFoundError:
        pass

    raise RuntimeError(
        "Cannot extract video from tweet URL.\n"
        "Options:\n"
        "  1. Install yt-dlp: brew install yt-dlp\n"
        "  2. Use direct video URL (video.twimg.com/...)\n"
        "  3. Use twittervideodownloader.com to get direct URL"
    )


def convert_gif_to_mp4(gif_path: str, temp_dir: str) -> str:
    """Convert GIF to MP4 using ffmpeg."""
    print("Converting GIF to MP4...", file=sys.stderr)
    mp4_path = os.path.join(temp_dir, "converted.mp4")

    try:
        result = subprocess.run(
            ['ffmpeg', '-i', gif_path, '-movflags', 'faststart', '-pix_fmt', 'yuv420p',
             '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-y', mp4_path],
            capture_output=True,
            text=True
        )
        if result.returncode == 0 and os.path.exists(mp4_path):
            print("Converted successfully.", file=sys.stderr)
            return mp4_path
    except FileNotFoundError:
        pass

    raise RuntimeError(
        "Cannot convert GIF to MP4.\n"
        "Install ffmpeg: brew install ffmpeg"
    )


def get_video_file(source: str) -> tuple[str, bool]:
    """
    Get video file from source (path or URL).
    Returns (file_path, is_temp) tuple.
    """
    if not is_url(source):
        # Local file
        return source, False

    # Create temp directory
    temp_dir = tempfile.mkdtemp(prefix="video_analysis_")

    if is_tweet_url(source):
        return download_tweet_video(source, temp_dir), True
    elif is_direct_media_url(source):
        return download_media(source, temp_dir), True
    else:
        # Try as direct video URL anyway
        return download_media(source, temp_dir), True


def analyze_video(source: str, custom_prompt: str = None, micro_mode: bool = False, use_flash: bool = True) -> dict:
    """Upload video to Gemini and analyze it.

    Args:
        source: Path or URL to video/GIF/YouTube
        custom_prompt: Override the default prompt
        micro_mode: Use detailed micro-interaction prompt for 1:1 recreation
        use_flash: Use cheaper Flash model (default True). Set False for Pro.
    """

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)

    # Select model (Flash is 4x cheaper, Pro is more capable)
    model = "gemini-2.5-flash" if use_flash else "gemini-3-pro-preview"
    print(f"Using {model}...", file=sys.stderr)

    # Select prompt: custom > micro mode > default
    if custom_prompt:
        prompt = custom_prompt
    elif micro_mode:
        print("Using micro-interaction prompt for detailed extraction...", file=sys.stderr)
        prompt = MICROINTERACTION_PROMPT
    else:
        prompt = ANALYSIS_PROMPT

    # Handle YouTube URLs natively (no download needed)
    if is_url(source) and is_youtube_url(source):
        print(f"Processing YouTube video directly...", file=sys.stderr)
        video_part = types.Part.from_uri(file_uri=source, mime_type='video/mp4')
        response = client.models.generate_content(
            model=model,
            contents=[video_part, prompt]
        )
    else:
        # Download/load file for non-YouTube sources
        video_path, is_temp = get_video_file(source)

        try:
            path = Path(video_path)
            if not path.exists():
                raise FileNotFoundError(f"Video file not found: {video_path}")

            # Supported formats
            supported = {'.mp4', '.mpeg', '.mov', '.avi', '.flv', '.mpg', '.webm', '.wmv', '.3gpp', '.gif'}
            if path.suffix.lower() not in supported:
                raise ValueError(f"Unsupported format: {path.suffix}. Supported: {supported}")

            # Convert GIF to MP4 (Gemini doesn't accept GIF directly)
            if path.suffix.lower() == '.gif':
                temp_dir = tempfile.mkdtemp(prefix="gif_convert_")
                video_path = convert_gif_to_mp4(str(path), temp_dir)
                path = Path(video_path)
                is_temp = True

            print(f"Uploading {path.name}...", file=sys.stderr)
            video_file = client.files.upload(file=str(path))
            print(f"Upload complete. Waiting for processing...", file=sys.stderr)

            # Poll until file is ACTIVE
            while video_file.state.name == "PROCESSING":
                print("  Still processing...", file=sys.stderr)
                time.sleep(5)
                video_file = client.files.get(name=video_file.name)

            if video_file.state.name != "ACTIVE":
                raise RuntimeError(f"File processing failed: {video_file.state.name}")

            print(f"File ready. Analyzing with Gemini...", file=sys.stderr)

            response = client.models.generate_content(
                model=model,
                contents=[video_file, prompt]
            )
        finally:
            # Clean up temp file
            if is_temp and os.path.exists(video_path):
                os.remove(video_path)
                try:
                    os.rmdir(os.path.dirname(video_path))
                except:
                    pass

    # Extract JSON from response
    text = response.text

    # Try to parse as JSON, handling markdown code blocks
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        # Return raw text if not valid JSON
        return {"raw_analysis": text, "parse_error": "Could not parse as JSON"}


def main():
    # Parse args
    args = sys.argv[1:]
    micro_mode = False
    use_pro = False
    custom_prompt = None
    source = None

    # Handle flags
    filtered_args = []
    for arg in args:
        if arg == '--micro':
            micro_mode = True
        elif arg == '--pro':
            use_pro = True
        else:
            filtered_args.append(arg)

    if len(filtered_args) < 1:
        print("Usage: video_to_claude.py [--micro] [--pro] <source>", file=sys.stderr)
        print("\nAnalyze videos with Gemini, get build instructions for Claude.", file=sys.stderr)
        print("\nOptions:", file=sys.stderr)
        print("  --micro   Detailed specs for 1:1 UI recreation (colors, timing, easing)", file=sys.stderr)
        print("  --pro     Use Gemini Pro instead of Flash (4x cost, better quality)", file=sys.stderr)
        print("\nSupported sources:", file=sys.stderr)
        print("  YouTube:     https://youtube.com/watch?v=...", file=sys.stderr)
        print("  Local file:  /path/to/video.mp4 or animation.gif", file=sys.stderr)
        print("  Direct URL:  https://video.twimg.com/.../video.mp4", file=sys.stderr)
        print("  GIF URL:     https://...cloudfront.net/.../demo.gif", file=sys.stderr)
        print("\nExamples:", file=sys.stderr)
        print("  video_to_claude.py https://youtube.com/watch?v=...   # Analyze tutorial", file=sys.stderr)
        print("  video_to_claude.py --micro button.gif                # Clone UI 1:1", file=sys.stderr)
        print("  video_to_claude.py --pro --micro interaction.gif     # Best quality", file=sys.stderr)
        sys.exit(1)

    source = filtered_args[0]
    custom_prompt = filtered_args[1] if len(filtered_args) > 1 else None

    try:
        result = analyze_video(source, custom_prompt, micro_mode=micro_mode, use_flash=not use_pro)
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
