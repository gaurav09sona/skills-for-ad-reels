#!/usr/bin/env python3
"""
Validate Alight Motion XML files against the XSD schemas.

Usage:
    python validate_xml.py <file.xml> [<file2.xml> ...]
    python validate_xml.py --type=effect <file.xml>
    python validate_xml.py --type=shape <file.xml>
    python validate_xml.py --type=scene <file.xml>

If --type is omitted, the type is inferred from the root element.
"""
import sys
import os
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

# lxml is needed for XSD validation; fall back to basic checks if not available
try:
    from lxml import etree as lxml_etree
    HAS_LXML = True
except ImportError:
    HAS_LXML = False

SCHEMA_DIR = Path(__file__).parent.parent / "schemas"

SCHEMAS = {
    "effect": SCHEMA_DIR / "effect.xsd",
    "shape": SCHEMA_DIR / "shape.xsd",
    "scene": SCHEMA_DIR / "scene.xsd",
}

def infer_type(xml_path):
    """Infer the XML type from the root element."""
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        return root.tag
    except ET.ParseError as e:
        return None

def validate_with_lxml(xml_path, schema_type):
    """Validate using lxml's XSD support."""
    schema_path = SCHEMAS[schema_type]
    if not schema_path.exists():
        return [f"Schema not found: {schema_path}"]
    
    try:
        schema = lxml_etree.XMLSchema(lxml_etree.parse(str(schema_path)))
        doc = lxml_etree.parse(str(xml_path))
        schema.assertValid(doc)
        return []
    except lxml_etree.DocumentInvalid as e:
        return [str(e)]
    except Exception as e:
        return [f"Parse error: {e}"]

def validate_basic(xml_path, schema_type):
    """Basic validation without lxml: well-formedness + root tag check."""
    errors = []
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except ET.ParseError as e:
        return [f"XML parse error: {e}"]
    
    if root.tag != schema_type:
        errors.append(f"Root element is <{root.tag}>, expected <{schema_type}>")
    
    # Type-specific checks
    if schema_type == "effect":
        errors.extend(validate_effect(root))
    elif schema_type == "shape":
        errors.extend(validate_shape(root))
    elif schema_type == "scene":
        errors.extend(validate_scene(root))
    
    return errors

def validate_effect(root):
    errors = []
    if not root.get("id"):
        errors.append("<effect> missing required 'id' attribute")
    if not root.get("name"):
        errors.append("<effect> missing required 'name' attribute")
    
    params = root.find("params")
    if params is None:
        errors.append("<effect> missing required <params> element")
    else:
        # Check param ids are unique
        ids = set()
        for p in params:
            pid = p.get("id")
            if pid:
                if pid in ids:
                    errors.append(f"Duplicate param id: {pid}")
                ids.add(pid)
    
    # Check shader exists
    shaders = root.findall("shader")
    if not shaders:
        errors.append("<effect> should have at least one <shader> block")
    
    for s in shaders:
        if not s.get("type"):
            errors.append("<shader> missing 'type' attribute")
    
    return errors

def validate_shape(root):
    errors = []
    if not root.get("id"):
        errors.append("<shape> missing required 'id' attribute")
    if not root.get("name"):
        errors.append("<shape> missing required 'name' attribute")
    
    params = root.find("params")
    if params is None:
        errors.append("<shape> missing required <params> element")
    
    script = root.find("script")
    if script is None:
        errors.append("<shape> missing required <script> element")
    else:
        text = script.text or ""
        if "function getPath" not in text and "getPath(" not in text:
            errors.append("<script> must define getPath(params) function")
    
    # Check handle params exist
    param_ids = set()
    if params is not None:
        for p in params:
            pid = p.get("id")
            if pid:
                param_ids.add(pid)
    
    for h in root.findall("handle"):
        hparam = h.get("param")
        if hparam and hparam not in param_ids:
            errors.append(f"<handle> references unknown param: {hparam}")
    
    return errors

def validate_scene(root):
    errors = []
    if not root.get("width"):
        errors.append("<scene> missing required 'width' attribute")
    if not root.get("height"):
        errors.append("<scene> missing required 'height' attribute")
    if not root.get("totalTime"):
        errors.append("<scene> missing required 'totalTime' attribute")
    if not root.get("fps"):
        errors.append("<scene> missing required 'fps' attribute")
    
    # Check layer timing
    for layer in root:
        if layer.tag in ("shape", "text", "drawing", "color", "group", "audio", "camera", "null"):
            start = layer.get("startTime")
            end = layer.get("endTime")
            if start and end:
                try:
                    s = int(start)
                    e = int(end)
                    if s >= e:
                        errors.append(f"Layer {layer.get('id')}: startTime ({s}) >= endTime ({e})")
                except ValueError:
                    errors.append(f"Layer {layer.get('id')}: startTime/endTime not integers")
            
            # Check keyframe times are strictly increasing
            for prop in layer.iter("property"):
                kfs = prop.findall("kf")
                if len(kfs) > 1:
                    last_t = None
                    for kf in kfs:
                        try:
                            t = float(kf.get("t", "0"))
                            if last_t is not None and t <= last_t:
                                errors.append(f"Property '{prop.get('name')}': kf t values must be strictly increasing")
                                break
                            last_t = t
                        except ValueError:
                            errors.append(f"Property '{prop.get('name')}': invalid kf t value")
                            break
    
    return errors

def main():
    parser = argparse.ArgumentParser(description="Validate Alight Motion XML files")
    parser.add_argument("files", nargs="+", help="XML files to validate")
    parser.add_argument("--type", choices=["effect", "shape", "scene"],
                       help="XML type (default: inferred from root)")
    args = parser.parse_args()
    
    total_errors = 0
    for xml_file in args.files:
        path = Path(xml_file)
        if not path.exists():
            print(f"❌ {xml_file}: FILE NOT FOUND")
            total_errors += 1
            continue
        
        schema_type = args.type
        if not schema_type:
            inferred = infer_type(path)
            if inferred in SCHEMAS:
                schema_type = inferred
            else:
                print(f"❌ {xml_file}: Could not infer type (root=<{inferred}>)")
                total_errors += 1
                continue
        
        if HAS_LXML:
            errors = validate_with_lxml(path, schema_type)
        else:
            errors = validate_basic(path, schema_type)
        
        if errors:
            print(f"❌ {xml_file} ({schema_type}):")
            for e in errors:
                print(f"   {e}")
            total_errors += len(errors)
        else:
            print(f"✅ {xml_file} ({schema_type}): valid")
    
    if total_errors:
        print(f"\n{total_errors} error(s) found.")
        sys.exit(1)
    else:
        print(f"\nAll files valid.")
        sys.exit(0)

if __name__ == "__main__":
    main()
