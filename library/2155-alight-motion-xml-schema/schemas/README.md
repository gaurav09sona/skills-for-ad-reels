# Schemas

XSD schemas for validating Alight Motion XML files.

## Files

| Schema | Validates | Root element |
|--------|-----------|--------------|
| `effect.xsd` | Effect definitions (`assets/effects/*.xml`) | `<effect>` |
| `shape.xsd` | Shape definitions (`assets/shapes/*.xml`) | `<shape>` |
| `scene.xsd` | Scene/project files (exported XML) | `<scene>` |

## Usage

```bash
# Validate with lxml (recommended)
python ../tools/validate_xml.py --type=effect my-effect.xml

# Validate without lxml (basic checks only)
python ../tools/validate_xml.py --type=scene my-scene.xml
```

## Notes

- These schemas are **permissive** — they validate structure but allow
  forward-compatible unknown attributes (so future AM versions don't
  break validation).
- The schemas were synthesized from statistical analysis of all 320
  effect XMLs, 20 shape XMLs, and 13 preset XMLs in the decompiled APK.
- Some real-world AM files may use elements not yet covered by these
  schemas (e.g. `<stroke>`, `<border>`, `<shadow>` on text layers).
  Open an issue if you find one.
