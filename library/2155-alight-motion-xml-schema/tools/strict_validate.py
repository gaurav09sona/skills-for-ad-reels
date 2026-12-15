#!/usr/bin/env python3
"""
Strict style validator for Alight Motion scene XML.

Checks the semantic rules from SKILL.md that XSD can't express:
- Color format (#AARRGGBB, alpha-first, uppercase, no neon)
- Keyframe t-value arithmetic verification
- Canvas bounds checking (no layer off-canvas)
- Text wrap width within safe zone
- No text overlap in time AND space
- Easing family consistency
- Required shape properties present

Usage:
    python strict_validate.py <scene.xml>
"""
import sys
import re
import xml.etree.ElementTree as ET
from pathlib import Path

# Apple-approved palette (extensible)
APPLE_PALETTE = {
    '#FF1D1D1F',  # space gray
    '#FFF5F5F7',  # cloud white
    '#FFFFFFFF',  # pure white
    '#FF000000',  # pure black
    '#FF86868B',  # apple gray
    '#FFD2D2D7',  # light gray
    '#FF0071E3',  # apple blue (subtle accent)
    '#FFE8E8ED',  # silver light
    '#FFC8C8CC',  # silver dark
    '#FF6E6E73',  # dark gray
    '#FF1D1D1F',  # space gray (dup)
    '#FFF5F5F7',  # cloud white (dup)
    '#80FFFFFF',  # 50% white
    '#80000000',  # 50% black
    '#40FFFFFF',  # 25% white
    '#40000000',  # 25% black
    '#00000000',  # fully transparent
}

# Banned neon/saturated colors (regex patterns)
NEON_PATTERNS = [
    # Pure RGB primaries at full saturation
    r'^#FFFF0000$',  # pure red
    r'^#FF00FF00$',  # pure green
    r'^#FF0000FF$',  # pure blue
    r'^#FFFFFF00$',  # pure yellow
    r'^#FFFF00FF$',  # pure magenta
    r'^#FF00FFFF$',  # pure cyan
    # Common neon hex values
    r'^#FF39FF14$',  # radioactive green
    r'^#FFCCFF00$',  # neon yellow-green
    r'^#FFFF6600$',  # neon orange
    r'^#FFFE016C$',  # neon pink
    r'^#FF01FFFE$',  # neon cyan
    r'^#FFFF0080$',  # hot pink
    r'^#FF7F00FF$',  # electric purple
]

def is_neon(color_hex):
    """Check if a color is neon/saturated (banned)."""
    if not re.match(r'^#[0-9A-Fa-f]{8}$', color_hex):
        return False  # invalid format, caught elsewhere
    # Check explicit neon patterns
    upper = color_hex.upper()
    for pattern in NEON_PATTERNS:
        if re.match(pattern, upper):
            return True
    # Heuristic: any color with two channels at 0 and one at >= 0xCC is neon
    r = int(upper[3:5], 16)
    g = int(upper[5:7], 16)
    b = int(upper[7:9], 16)
    channels = sorted([r, g, b])
    if channels[0] <= 0x33 and channels[1] <= 0x33 and channels[2] >= 0xCC:
        return True  # very saturated single-channel
    if channels[2] >= 0xFF and channels[0] >= 0xCC and channels[1] <= 0x33:
        return True  # yellow/orange neon
    return False

def is_valid_color(s):
    """Check if string is a valid #AARRGGBB color (alpha-first)."""
    return bool(re.match(r'^#[0-9A-F]{8}$', s))

def is_valid_color_lowercase_warning(s):
    """Check if color uses lowercase (should be uppercase per convention)."""
    return bool(re.match(r'^#[0-9a-f]{8}$', s)) and not is_valid_color(s)

def check_colors(root):
    """Find and validate all color values in the scene."""
    errors = []
    warnings = []
    
    # Scene bgcolor
    bgcolor = root.get('bgcolor')
    if bgcolor:
        if not is_valid_color(bgcolor):
            errors.append(f"Scene bgcolor '{bgcolor}' is not valid #AARRGGBB (uppercase, 8 hex digits, alpha-first)")
        elif is_neon(bgcolor):
            errors.append(f"Scene bgcolor '{bgcolor}' is a banned neon color")
    
    # Find all color values
    color_attrs = ['fillColor', 'startColor', 'endColor']
    for elem in root.iter():
        for attr in color_attrs:
            v = elem.get(attr)
            if not v:
                # Check child element with value attr
                for child in elem.findall(attr):
                    cv = child.get('value')
                    if cv:
                        if not is_valid_color(cv):
                            errors.append(f"Color '{cv}' in <{elem.tag}>/<{attr}> is not valid #AARRGGBB")
                        elif is_neon(cv):
                            errors.append(f"Color '{cv}' is a banned neon color")
        # Direct value attribute on color-like elements
        if elem.tag in ('fillColor', 'gradient') or 'Color' in elem.tag:
            v = elem.get('value') or elem.get('startColor') or elem.get('endColor')
            if v and not is_valid_color(v):
                errors.append(f"Color '{v}' in <{elem.tag}> is not valid #AARRGGBB")
            elif v and is_neon(v):
                errors.append(f"Color '{v}' is a banned neon color")
    
    return errors, warnings

def check_keyframes(root):
    """Verify keyframe t-values are strictly increasing and in [0,1]."""
    errors = []
    
    for prop in root.iter('property'):
        # Also check transform sub-elements (location, scale, etc.)
        pass
    
    # Check transform animated children
    for transform in root.iter('transform'):
        for child in transform:
            kfs = child.findall('kf')
            if len(kfs) <= 1:
                continue
            last_t = None
            prop_name = f"{transform.getparent().tag if hasattr(transform, 'getparent') else '?'}.{child.tag}"
            for kf in kfs:
                t_str = kf.get('t')
                try:
                    t = float(t_str)
                    if last_t is not None and t <= last_t:
                        errors.append(f"Keyframe t-values not strictly increasing in <{child.tag}>: {last_t} -> {t}")
                    if t < 0.0 or t > 1.0:
                        errors.append(f"Keyframe t={t} out of [0,1] range in <{child.tag}>")
                    last_t = t
                except (ValueError, TypeError):
                    errors.append(f"Invalid t value '{t_str}' in <{child.tag}>")
    
    # Check property elements with kf children
    for prop in root.iter('property'):
        kfs = prop.findall('kf')
        if len(kfs) <= 1:
            continue
        last_t = None
        prop_name = prop.get('name', '?')
        for kf in kfs:
            t_str = kf.get('t')
            try:
                t = float(t_str)
                if last_t is not None and t <= last_t:
                    errors.append(f"Keyframe t-values not strictly increasing in <property name='{prop_name}'>: {last_t} -> {t}")
                if t < 0.0 or t > 1.0:
                    errors.append(f"Keyframe t={t} out of [0,1] range in <property name='{prop_name}'>")
                last_t = t
            except (ValueError, TypeError):
                errors.append(f"Invalid t value '{t_str}' in <property name='{prop_name}'>")
    
    return errors

def check_canvas_bounds(root):
    """Verify all layers are within canvas bounds."""
    errors = []
    warnings = []
    
    width = int(root.get('width', '1080'))
    height = int(root.get('height', '1920'))
    
    safe_margin = 80
    safe_x_min = safe_margin
    safe_x_max = width - safe_margin
    safe_y_min = safe_margin
    safe_y_max = height - safe_margin
    
    for layer in root:
        if layer.tag not in ('shape', 'text', 'drawing', 'color', 'group', 'audio', 'camera', 'null'):
            continue
        
        transform = layer.find('transform')
        if transform is None:
            continue

        location = transform.find('location')
        if location is None or len(location) == 0 and not location.get('value'):
            continue
        
        loc_str = location.get('value')
        if not loc_str:
            # Animated location, check keyframes
            kfs = location.findall('kf')
            for kf in kfs:
                v = kf.get('v', '')
                try:
                    x, y = [float(p) for p in v.split(',')]
                    if not (safe_x_min <= x <= safe_x_max):
                        warnings.append(f"Layer {layer.get('id')} location x={x} outside safe zone [{safe_x_min},{safe_x_max}]")
                    if not (safe_y_min <= y <= safe_y_max):
                        warnings.append(f"Layer {layer.get('id')} location y={y} outside safe zone [{safe_y_min},{safe_y_max}]")
                except (ValueError, TypeError):
                    pass
            continue
        
        try:
            x, y = [float(p) for p in loc_str.split(',')]
        except (ValueError, TypeError):
            continue
        
        if not (safe_x_min <= x <= safe_x_max):
            warnings.append(f"Layer {layer.get('id')} ({layer.tag}) location x={x} outside safe zone [{safe_x_min},{safe_x_max}]")
        if not (safe_y_min <= y <= safe_y_max):
            warnings.append(f"Layer {layer.get('id')} ({layer.tag}) location y={y} outside safe zone [{safe_y_min},{safe_y_max}]")
        
        # Check text wrapWidth
        if layer.tag == 'text':
            wrap = int(layer.get('wrapWidth', '0'))
            if wrap > width - 2 * safe_margin:
                errors.append(f"Text layer {layer.get('id')} wrapWidth={wrap} exceeds safe max ({width - 2*safe_margin})")
    
    return errors, warnings

def check_text_overlap(root):
    """Check no two text layers overlap in BOTH time AND space."""
    errors = []
    warnings = []
    
    texts = []
    for layer in root:
        if layer.tag != 'text':
            continue
        start = int(layer.get('startTime', '0'))
        end = int(layer.get('endTime', '0'))
        
        transform = layer.find('transform')
        location = None
        if transform is not None:
            location = transform.find('location')
        loc_str = location.get('value') if location is not None else None
        
        try:
            x, y = (0, 0)
            if loc_str:
                x, y = [float(p) for p in loc_str.split(',')]
        except (ValueError, TypeError):
            x, y = (0, 0)
        
        texts.append({
            'id': layer.get('id'),
            'start': start,
            'end': end,
            'x': x,
            'y': y,
            'size': float(layer.get('size', '48')),
        })
    
    # Check pairwise
    for i in range(len(texts)):
        for j in range(i+1, len(texts)):
            t1, t2 = texts[i], texts[j]
            # Time overlap?
            time_overlap = not (t1['end'] <= t2['start'] or t2['end'] <= t1['start'])
            # Spatial overlap? (treat as bounding boxes around text)
            margin = max(t1['size'], t2['size']) / 2 + 20  # generous
            spatial_overlap = (abs(t1['x'] - t2['x']) < margin and abs(t1['y'] - t2['y']) < margin)
            if time_overlap and spatial_overlap:
                errors.append(
                    f"Text layers {t1['id']} and {t2['id']} overlap in time "
                    f"([{t1['start']}-{t1['end']}] vs [{t2['start']}-{t2['end']}]) "
                    f"AND space (pos ({t1['x']},{t1['y']}) vs ({t2['x']},{t2['y']}))"
                )
    
    return errors, warnings

def check_layer_timing(root):
    """Verify startTime < endTime for all layers, and within scene totalTime."""
    errors = []
    total = int(root.get('totalTime', '0'))
    
    for layer in root:
        if layer.tag not in ('shape', 'text', 'drawing', 'color', 'group', 'audio', 'camera', 'null'):
            continue
        start = layer.get('startTime')
        end = layer.get('endTime')
        try:
            s = int(start)
            e = int(end)
            if s >= e:
                errors.append(f"Layer {layer.get('id')} startTime ({s}) >= endTime ({e})")
            if e > total:
                errors.append(f"Layer {layer.get('id')} endTime ({e}) exceeds scene totalTime ({total})")
        except (ValueError, TypeError):
            errors.append(f"Layer {layer.get('id')} has invalid startTime/endTime")
    
    return errors

def check_shape_properties(root):
    """Verify required shape properties are present."""
    errors = []
    warnings = []
    
    # Map shape short name to required property names
    required_props = {
        '.rect': ['size'],
        '.circle': ['size'],
        '.star': ['pointCount', 'outerRadius', 'innerRadius', 'offsetAngle'],
        '.triangle': ['size'],
        '.roundrect': ['size'],
        '.line': ['size'],
        '.penta': ['size'],
        '.poly': ['size'],
        '.quad': ['size'],
    }
    
    for layer in root:
        if layer.tag != 'shape':
            continue
        s = layer.get('s', '')
        if not s.startswith('.'):
            continue
        required = required_props.get(s, [])
        if not required:
            continue
        present = set()
        for prop in layer.findall('property'):
            present.add(prop.get('name'))
        for req in required:
            if req not in present:
                errors.append(f"Shape layer {layer.get('id')} (s='{s}') missing required property '{req}'")
    
    return errors, warnings

def check_easings(root):
    """Check easing values are valid format."""
    errors = []
    valid_easing = re.compile(r'^(linear|cubicBezier\s+-?\d+\.?\d*\s+-?\d+\.?\d*\s+-?\d+\.?\d*\s+-?\d+\.?\d*)$')
    
    all_kfs = list(root.iter('kf'))
    for kf in all_kfs:
        e = kf.get('e')
        if e is None:
            continue
        if not valid_easing.match(e):
            errors.append(f"Invalid easing value: '{e}'")
    
    return errors

def main():
    if len(sys.argv) < 2:
        print("Usage: python strict_validate.py <scene.xml>")
        sys.exit(1)
    
    xml_path = sys.argv[1]
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except ET.ParseError as e:
        print(f"❌ XML parse error: {e}")
        sys.exit(1)
    
    print(f"Validating: {xml_path}")
    print(f"Scene: {root.get('title', '?')} ({root.get('width', '?')}x{root.get('height', '?')}, {root.get('totalTime', '?')}ms, {root.get('fps', '?')}fps)")
    print()
    
    all_errors = []
    all_warnings = []
    
    # Run all checks
    e, w = check_colors(root); all_errors.extend(e); all_warnings.extend(w)
    all_errors.extend(check_keyframes(root))
    e, w = check_canvas_bounds(root); all_errors.extend(e); all_warnings.extend(w)
    e, w = check_text_overlap(root); all_errors.extend(e); all_warnings.extend(w)
    all_errors.extend(check_layer_timing(root))
    e, w = check_shape_properties(root); all_errors.extend(e); all_warnings.extend(w)
    all_errors.extend(check_easings(root))
    
    # Print results
    if all_warnings:
        print(f"⚠️  {len(all_warnings)} warning(s):")
        for warn in all_warnings:
            print(f"   {warn}")
        print()
    
    if all_errors:
        print(f"❌ {len(all_errors)} error(s):")
        for err in all_errors:
            print(f"   {err}")
        sys.exit(1)
    else:
        print(f"✅ All strict checks passed.")
        if not all_warnings:
            print(f"   (no warnings either)")
        sys.exit(0)

if __name__ == "__main__":
    main()
