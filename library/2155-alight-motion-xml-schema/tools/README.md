# Tools

Helper scripts for working with Alight Motion XML files.

## `validate_xml.py`

Validates XML files against the XSD schemas in `schemas/`.

### Requirements

- Python 3.8+
- Optional: `lxml` (for full XSD validation). Without lxml, falls back
  to basic structural checks.

### Install lxml (recommended)

```bash
pip install lxml
```

### Usage

```bash
# Auto-detect type from root element
python validate_xml.py my-effect.xml

# Specify type explicitly
python validate_xml.py --type=effect my-effect.xml
python validate_xml.py --type=shape my-shape.xml
python validate_xml.py --type=scene my-scene.xml

# Validate multiple files
python validate_xml.py *.xml
```

### Output

- `✅ file.xml (type): valid` on success
- `❌ file.xml (type):` followed by error list on failure
- Exit code 0 if all valid, 1 if any errors

## `generate_effect.py`

Generates a complete `<scene>` XML from a JSON spec. Useful for
AI-driven generation pipelines.

### Usage

```bash
python generate_effect.py --spec scene.json --out my-scene.xml
```

### Spec format

See `examples/scene-spec.json` below. The spec is a JSON object with
`title`, `width`, `height`, `fps`, `duration_ms`, and a `layers` array.

Each layer has:
- `type`: `shape`, `text`, `drawing`, `color`, `group`, `audio`, `camera`, `null`
- `shape`: the short name (e.g. `.rect`, `.circle`, `.star`)
- `label`: display label
- `start_ms` / `end_ms`: timing in milliseconds
- `fill`: hex color (when `fill_type=color`)
- `transform`: `{location, scale, rotation, opacity}` — each can be a
  static value or a keyframe spec
- `properties`: shape-specific param values
- `effects`: array of `{id, locally_applied, properties}`

### Example spec

```json
{
  "title": "My Scene",
  "width": 1080,
  "height": 1920,
  "fps": 30,
  "duration_ms": 3000,
  "layers": [
    {
      "type": "shape",
      "shape": ".rect",
      "label": "My Rect",
      "fill": "#FFFF8800",
      "start_ms": 0,
      "end_ms": 3000,
      "transform": {
        "location": [540, 960],
        "opacity": [
          {"t": 0.0, "v": 0.0, "e": "linear"},
          {"t": 0.3, "v": 1.0, "e": "cubicBezier 0.0 0.0 0.58 1.0"}
        ]
      },
      "properties": {
        "size": {"type": "vec2", "value": "400.000000,400.000000"}
      }
    }
  ]
}
```

## `catalog_builder.py`

Rebuilds the `catalog/*.md` files from a freshly decompiled APK.

### Usage

```bash
python catalog_builder.py \
  --apktool-dir /path/to/decompiled/apktool/output \
  --catalog-dir ./catalog
```

Use this when a new AM version is released and you want to refresh the
catalogs.
