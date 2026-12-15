# Better-UI-UX API Contract

Version: 1.0.0
Protocol: Model Context Protocol (MCP) over stdio

## Error Format

All errors return:
```json
{
  "error": true,
  "code": "ERROR_CODE",
  "message": "Technical description",
  "userMessage": "Human-readable message",
  "context": {}
}
```

### Error Codes

| Code | HTTP-like | Description |
|------|-----------|-------------|
| DATA_FILE_NOT_FOUND | 500 | Required data file missing |
| DATA_FILE_INVALID_JSON | 500 | Data file corrupted |
| DATA_FILE_MISSING_FIELD | 500 | Expected field missing from data |
| SEARCH_INDEX_NOT_LOADED | 503 | Search not ready yet |
| SEARCH_QUERY_EMPTY | 400 | Empty search query |
| SEARCH_NO_RESULTS | 404 | No matching palettes |
| INVALID_HEX_COLOR | 400 | Bad hex color format |
| INVALID_ICON_NAME | 400 | Unknown icon template |
| INVALID_ANIMATION_TYPE | 400 | Unknown animation type |
| INVALID_STYLE | 400 | Unknown component style |
| MISSING_REQUIRED_PARAM | 400 | Required parameter not provided |
| GENERATION_FAILED | 500 | Generation error |
| SVG_RENDER_FAILED | 500 | SVG rendering error |
| FILE_READ_ERROR | 500 | File system error |
| CACHE_ERROR | 500 | Internal cache error |

---

## Tool: suggest_design_system

**Description**: Returns multiple curated design system candidates with fonts, colors, icons, and type scale.

**Required parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| projectName | string | The name of the project |

**Optional parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| description | string | undefined | Brief project description |
| mood | enum | "minimal" | Project mood/tone |
| customColors | object | undefined | Exact colors to use |

**mood enum values**: corporate, playful, minimal, modern, elegant, brutalist, saas, creative, luxury, tech, health, education, gaming, fintech

**customColors schema**:
```json
{
  "primary": "#FF5733",
  "secondary": "#33FF57",
  "accent": "#5733FF",
  "background": "#FFFFFF",
  "text": "#000000"
}
```

**Returns**:
```json
{
  "candidates": [
    {
      "name": "Palette Name",
      "description": "Why this palette fits",
      "headingFont": {
        "family": "Font Name",
        "weights": [700, 800],
        "googleFontsURL": "https://..."
      },
      "bodyFont": {
        "family": "Font Name",
        "weights": [400, 500],
        "googleFontsURL": "https://..."
      },
      "colorPalette": {
        "primary": "#hex",
        "secondary": "#hex",
        "accent": "#hex",
        "background": "#hex",
        "text": "#hex"
      },
      "iconSet": {
        "set": "lucide|phosphor|tabler",
        "reason": "Why this icon set"
      },
      "typeScale": {
        "baseSize": "16px",
        "ratio": 1.25,
        "h1": "32px",
        "h2": "25px",
        "h3": "20px",
        "h4": "16px",
        "h5": "16px",
        "h6": "16px"
      },
      "paletteId": "palette-slug",
      "wcagAA": true,
      "wcagAAA": false
    }
  ],
  "customColorsApplied": false
}
```

**Validation**: projectName is required. If customColors is provided, individual hex values are validated.

---

## Tool: search_palettes

**Description**: BM25 search over 172 curated palettes with synonym expansion, IDF weighting, and category boosting.

**Required parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| query | string | 2-5 keyword search query |

**Optional parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| limit | number | 10 | Max results |

**Returns**:
```json
{
  "query": "fintech dark",
  "results": [
    {
      "id": "fintech-corporate",
      "name": "Fintech Corporate",
      "colors": ["#hex", "#hex", "#hex", "#hex", "#hex"],
      "moods": ["corporate"],
      "industry": ["finance"],
      "style": ["dark"],
      "wcagAA": true,
      "wcagAAA": false,
      "harmony": "complementary",
      "temperature": "cool",
      "score": 8.542
    }
  ],
  "totalFound": 5
}
```

---

## Tool: transform_component

**Description**: Applies visual style transformation to HTML/JSX.

**Required parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| sourceCode | string | HTML/JSX to transform |

**Optional parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| targetStyle | enum | "glassmorphism" | Style to apply |

**targetStyle enum**: glassmorphism, neumorphism, brutalist, minimal animated

**Returns**:
```json
{
  "html": "<transformed html>",
  "css": ".class { ... }",
  "js": "lucide.createIcons();\n",
  "requiredLibraries": ["gsap", "lucide"]
}
```

---

## Tool: generate_logo

**Description**: Generates minimal geometric SVG logos.

**Required parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| companyName | string | Company or project name |

**Optional parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| style | enum | "minimal" | Logo style |

**style enum**: minimal, geometric, abstract

**Returns**:
```json
{
  "companyName": "Acme",
  "style": "minimal",
  "svg": "<svg>...</svg>"
}
```

---

## Tool: generate_icon

**Description**: Creates parametric SVG icons from 114 shape-composed icons (circle, rect, line, path, ellipse, polygon).

**Required parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| iconName | string | Icon template name |

**Optional parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| color | string | "#111827" | Hex color |
| size | number | 24 | Size in pixels |
| strokeWidth | number | 2 | Stroke width |
| fill | boolean | false | Fill shapes |
| animated | boolean | false | Add CSS animation |
| animationType | enum | "bounce" | Animation type |

**animationType enum**: spin, bounce, draw, pulse

**Available icons**: home, search, user, heart, star, settings, mail, bell, check, plus, minus, arrow_right, arrow_left, close, menu, globe, lock, unlock, calendar, clock, camera, download, upload, trash, edit, eye, zap, cloud, code, bookmark, layers, terminal, database

**Returns**:
```json
{
  "name": "home",
  "svg": "<svg>...</svg>",
  "size": 24,
  "color": "#111827",
  "fill": false,
  "animated": false,
  "shapeCount": 2,
  "availableIcons": ["home", "search", ...]
}
```

---

## Tool: inject_animations

**Description**: GSAP + ScrollTrigger animation injection.

**Required parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| htmlCode | string | HTML to annotate |

**Optional parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| type | enum | "scroll-reveal" | Animation type |
| duration | number | 0.8 | Duration in seconds |
| ease | string | "power3.out" | GSAP ease |
| yOffset | number | 40 | Reveal offset px |
| staggerDelay | number | 0.1 | Stagger delay seconds |

**type enum**: scroll-reveal, stagger, pin-scrub, hover-lift, combination

**Returns**:
```json
{
  "html": "<annotated html>",
  "css": ".gsap-reveal { ... }",
  "js": "gsap.registerPlugin(ScrollTrigger);\n...",
  "requiredLibraries": ["gsap", "@gsap/scrolltrigger"],
  "setupInstructions": {
    "npm": "npm install gsap",
    "cdn": ["https://...gsap.min.js", "https://...ScrollTrigger.min.js"],
    "note": "Include both GSAP core and ScrollTrigger plugin."
  }
}
```
