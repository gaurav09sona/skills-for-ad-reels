# Examples

Sample XML files demonstrating each format.

## Scene examples (`scenes/`)

| File | Description |
|------|-------------|
| `minimal-scene.xml` | Smallest valid scene — one static orange rectangle |
| `animated-star.xml` | Star with fade-in, rotation, scale keyframes |
| `effect-shake.xml` | Rectangle with `shake2` effect (keyframed magnitude) |
| `text-typewriter.xml` | Text layer with `textprogress` (typewriter) effect |
| `multi-layer.xml` | 3-layer composition with gradient + blend modes |
| `scene-spec.json` | JSON spec for use with `tools/generate_effect.py` |

## Effect examples (`effects/`)

| File | Description |
|------|-------------|
| `custom-tint.xml` | Custom color tint effect with blend mode selector |

## Shape examples (`shapes/`)

| File | Description |
|------|-------------|
| `custom-hexagon.xml` | Regular hexagon shape with single radius param |

## Validating

```bash
# Validate all examples
python ../tools/validate_xml.py scenes/*.xml effects/*.xml shapes/*.xml
```

## Generating from spec

```bash
python ../tools/generate_effect.py --spec scenes/scene-spec.json --out /tmp/generated.xml
```

## Importing into Alight Motion

1. Transfer the XML file to your Android device
2. In Alight Motion: tap "Import" → select the XML
3. AM will create a new project from the scene

For media-referencing scenes, you'll need to either:
- Use `am-internal:///` URIs (requires packaging as `.alight` ZIP)
- Use `file:///` URIs pointing to on-device files
- Remove `<media>` references for testing
