# Catalog

Auto-generated catalogs of every effect, shape, and preset found in the
decompiled APK.

## Files

| File | Contents | Source |
|------|----------|--------|
| `effects.md` | All 315 effect definitions | `assets/effects/*.xml` |
| `shapes.md` | All 20 shape definitions | `assets/shapes/*.xml` |
| `presets.md` | All 13 preset packs | `assets/effects/presets/*.xml` |

## Regenerating

To rebuild after decompiling a new APK version:

```bash
python ../tools/catalog_builder.py \
  --apktool-dir /path/to/decompiled/apktool/output \
  --catalog-dir ./catalog
```

## Stats at a glance

- **315** effects across **12** categories
- **2,728** parameter declarations total
- **49** multi-pass effects
- **45** effects with `<script>` blocks
- **20** shapes
- **13** preset packs referencing **115** distinct effects and **6** distinct shapes
