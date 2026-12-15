#!/usr/bin/env python3
"""
Rebuild the catalog/ directory from a freshly decompiled APK.

Usage:
    python catalog_builder.py --apktool-dir /path/to/decompiled/apktool/output

This regenerates:
    catalog/effects.md
    catalog/shapes.md
    catalog/presets.md
"""
import argparse
import sys
from pathlib import Path

# Add the scripts directory to path so we can import the builders
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))

# The builders live in scripts/build_*_catalog.py but they have hardcoded
# paths. We import them as modules and override the paths.

def main():
    parser = argparse.ArgumentParser(description="Rebuild catalogs from decompiled APK")
    parser.add_argument("--apktool-dir", required=True,
                       help="Path to apktool decompiled output (containing assets/effects/, assets/shapes/)")
    parser.add_argument("--catalog-dir", required=True,
                       help="Path to catalog/ output directory")
    args = parser.parse_args()
    
    apktool_dir = Path(args.apktool_dir).resolve()
    catalog_dir = Path(args.catalog_dir).resolve()
    
    if not (apktool_dir / "assets" / "effects").exists():
        print(f"ERROR: {apktool_dir}/assets/effects/ not found")
        sys.exit(1)
    
    catalog_dir.mkdir(parents=True, exist_ok=True)
    
    # Build effects catalog
    print("Building effects catalog...")
    sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
    
    # Re-import with overridden paths
    import importlib.util
    
    # Effects
    spec = importlib.util.spec_from_file_location(
        "build_effects_catalog",
        str(Path(__file__).parent.parent.parent / "scripts" / "build_effects_catalog.py")
    )
    mod = importlib.util.module_from_spec(spec)
    mod.APK_EFFECTS_DIR = str(apktool_dir / "assets" / "effects")
    mod.OUT_FILE = str(catalog_dir / "effects.md")
    spec.loader.exec_module(mod)
    mod.main()
    
    # Shapes
    spec = importlib.util.spec_from_file_location(
        "build_shapes_catalog",
        str(Path(__file__).parent.parent.parent / "scripts" / "build_shapes_catalog.py")
    )
    mod = importlib.util.module_from_spec(spec)
    mod.APK_SHAPES_DIR = str(apktool_dir / "assets" / "shapes")
    mod.OUT_FILE = str(catalog_dir / "shapes.md")
    spec.loader.exec_module(mod)
    mod.main()
    
    # Presets
    spec = importlib.util.spec_from_file_location(
        "build_presets_catalog",
        str(Path(__file__).parent.parent.parent / "scripts" / "build_presets_catalog.py")
    )
    mod = importlib.util.module_from_spec(spec)
    mod.APK_PRESETS_DIR = str(apktool_dir / "assets" / "effects" / "presets")
    mod.OUT_FILE = str(catalog_dir / "presets.md")
    spec.loader.exec_module(mod)
    mod.main()
    
    print("\nDone! Catalogs written to:", catalog_dir)

if __name__ == "__main__":
    main()
