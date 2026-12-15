#!/usr/bin/env python3
"""
Generate a minimal Alight Motion scene XML from a JSON spec.

Usage:
    python generate_effect.py --spec scene.json --out my-scene.xml

Spec format (scene.json):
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
      },
      "effects": [
        {
          "id": "com.alightcreative.effects.shake2",
          "locally_applied": true,
          "properties": {
            "mag": {"type": "float", "keyframes": [
              {"t": 0.0, "v": "0.0"},
              {"t": 0.5, "v": "100.0", "e": "cubicBezier 0.42 0.0 0.58 1.0"},
              {"t": 1.0, "v": "0.0"}
            ]}
          }
        }
      ]
    }
  ]
}
"""
import argparse
import json
import sys
from pathlib import Path

def fmt_float(x):
    """Format a float with 6 decimal places (AM convention)."""
    return f"{float(x):.6f}"

def fmt_color(c):
    """Format a color as #AARRGGBB. Accepts #RRGGBB, #AARRGGBB, or 6/8 hex digits."""
    c = c.lstrip("#")
    if len(c) == 6:
        c = "FF" + c
    elif len(c) != 8:
        raise ValueError(f"Invalid color: {c}")
    return "#" + c.upper()

def fmt_vec2(arr):
    """Format a [x, y] array as 'x,y' string."""
    return f"{fmt_float(arr[0])},{fmt_float(arr[1])}"

def emit_kf(kf, indent):
    """Emit a single <kf> element."""
    t = fmt_float(kf["t"])
    v = kf["v"]
    if isinstance(v, list):
        v = fmt_vec2(v) if len(v) == 2 else ",".join(fmt_float(x) for x in v)
    elif isinstance(v, str) and v.startswith("#"):
        v = fmt_color(v)
    elif isinstance(v, (int, float)):
        v = fmt_float(v)
    
    e = kf.get("e")
    if e:
        return f'{indent}<kf t="{t}" v="{v}" e="{e}" />'
    return f'{indent}<kf t="{t}" v="{v}" />'

def emit_property(name, spec, indent):
    """Emit a <property> element. spec is either:
    - {"type": "float", "value": 0.5}
    - {"type": "vec2", "value": [1, 2]}
    - {"type": "float", "keyframes": [{"t":0,"v":0}, ...]}
    """
    ptype = spec["type"]
    if "keyframes" in spec:
        out = [f'{indent}<property name="{name}" type="{ptype}">']
        for kf in spec["keyframes"]:
            out.append(emit_kf(kf, indent + "  "))
        out.append(f'{indent}</property>')
        return "\n".join(out)
    else:
        v = spec["value"]
        if isinstance(v, list):
            if ptype == "vec2" or ptype == "size":
                v = fmt_vec2(v)
            elif ptype == "color":
                v = fmt_color(v) if isinstance(v, str) else fmt_color(f"#{v:08X}")
            else:
                v = ",".join(fmt_float(x) for x in v)
        elif isinstance(v, str) and v.startswith("#"):
            v = fmt_color(v)
        elif isinstance(v, (int, float)):
            v = fmt_float(v)
        return f'{indent}<property name="{name}" type="{ptype}" value="{v}" />'

def emit_transform(transform, indent):
    """Emit a <transform> block."""
    out = [f'{indent}<transform>']
    
    if "location" in transform:
        loc = transform["location"]
        if isinstance(loc, list):
            out.append(f'{indent}  <location value="{fmt_vec2(loc)}" />')
        elif isinstance(loc, dict) and "keyframes" in loc:
            out.append(f'{indent}  <location type="vec2">')
            for kf in loc["keyframes"]:
                out.append(emit_kf(kf, indent + "    "))
            out.append(f'{indent}  </location>')
    
    if "scale" in transform:
        sc = transform["scale"]
        if isinstance(sc, list):
            out.append(f'{indent}  <scale value="{fmt_vec2(sc)}" />')
        elif isinstance(sc, dict) and "keyframes" in sc:
            out.append(f'{indent}  <scale type="vec2">')
            for kf in sc["keyframes"]:
                out.append(emit_kf(kf, indent + "    "))
            out.append(f'{indent}  </scale>')
    
    if "rotation" in transform:
        rot = transform["rotation"]
        if isinstance(rot, (int, float)):
            out.append(f'{indent}  <rotation value="{fmt_float(rot)}" />')
        elif isinstance(rot, dict) and "keyframes" in rot:
            out.append(f'{indent}  <rotation type="float">')
            for kf in rot["keyframes"]:
                out.append(emit_kf(kf, indent + "    "))
            out.append(f'{indent}  </rotation>')
    
    if "opacity" in transform:
        op = transform["opacity"]
        if isinstance(op, (int, float)):
            out.append(f'{indent}  <opacity value="{fmt_float(op)}" />')
        elif isinstance(op, dict) and "keyframes" in op:
            out.append(f'{indent}  <opacity type="float">')
            for kf in op["keyframes"]:
                out.append(emit_kf(kf, indent + "    "))
            out.append(f'{indent}  </opacity>')
    
    out.append(f'{indent}</transform>')
    return "\n".join(out)

def emit_effect(effect, indent):
    """Emit an <effect> application block."""
    eid = effect["id"]
    la = "true" if effect.get("locally_applied", True) else "false"
    out = [f'{indent}<effect id="{eid}" locallyApplied="{la}">']
    
    for pname, pspec in effect.get("properties", {}).items():
        out.append(emit_property(pname, pspec, indent + "  "))
    
    out.append(f'{indent}</effect>')
    return "\n".join(out)

def emit_layer(layer, indent="  "):
    """Emit a single layer element."""
    ltype = layer["type"]
    label = layer.get("label", "")
    start = layer.get("start_ms", 0)
    end = layer.get("end_ms", 3000)
    fill_type = layer.get("fill_type", "color")
    s_attr = layer.get("shape", "")
    
    attrs = [
        f'id="{layer.get("id", 1)}"',
        f'label="{label}"',
        f'startTime="{start}"',
        f'endTime="{end}"',
        f'fillType="{fill_type}"',
    ]
    if s_attr:
        attrs.append(f's="{s_attr}"')
    
    # Text-specific
    if ltype == "text":
        if "size" in layer:
            attrs.append(f'size="{fmt_float(layer["size"])}"')
        if "font" in layer:
            attrs.append(f'font="{layer["font"]}"')
        if "wrap_width" in layer:
            attrs.append(f'wrapWidth="{layer["wrap_width"]}"')
        if "align" in layer:
            attrs.append(f'align="{layer["align"]}"')
    
    out = [f'{indent}<{ltype} {" ".join(attrs)}>']
    
    if "transform" in layer:
        out.append(emit_transform(layer["transform"], indent + "  "))
    
    if fill_type == "color" and "fill" in layer:
        out.append(f'{indent}  <fillColor value="{fmt_color(layer["fill"])}" />')
    
    if ltype == "text" and "content" in layer:
        out.append(f'{indent}  <content>{layer["content"]}</content>')
    
    # Properties
    for pname, pspec in layer.get("properties", {}).items():
        out.append(emit_property(pname, pspec, indent + "  "))
    
    # Effects
    for eff in layer.get("effects", []):
        out.append(emit_effect(eff, indent + "  "))
    
    # Blend mode
    if "blend_mode" in layer:
        out.append(f'{indent}  <blendMode value="{layer["blend_mode"]}" />')
    
    out.append(f'{indent}</{ltype}>')
    return "\n".join(out)

def generate_scene(spec):
    """Generate a complete scene XML from a JSON spec."""
    out = []
    out.append("<?xml version='1.0' encoding='UTF-8' ?>")
    out.append("<!-- Generated by generate_effect.py -->")
    
    title = spec.get("title", "Generated Scene")
    width = spec.get("width", 1080)
    height = spec.get("height", 1920)
    fps = spec.get("fps", 30)
    duration = spec.get("duration_ms", 3000)
    bgcolor = fmt_color(spec.get("bgcolor", "#FF000000"))
    
    scene_attrs = " ".join([
        f'title="{title}"',
        f'width="{width}"',
        f'height="{height}"',
        f'exportWidth="{spec.get("export_width", width)}"',
        f'exportHeight="{spec.get("export_height", height)}"',
        f'bgcolor="{bgcolor}"',
        f'totalTime="{duration}"',
        f'fps="{fps}"',
        f'modifiedTime="1700000000000"',
        f'amver="106"',
        f'ffver="101"',
        f'am="com.alightcreative.motion/5.0.0"',
        f'amplatform="android"',
    ])
    out.append(f"<scene {scene_attrs}>")
    
    # Layers
    for i, layer in enumerate(spec.get("layers", []), 1):
        if "id" not in layer:
            layer["id"] = i
        out.append(emit_layer(layer))
    
    out.append("</scene>")
    return "\n".join(out) + "\n"

def main():
    parser = argparse.ArgumentParser(description="Generate Alight Motion scene XML from JSON spec")
    parser.add_argument("--spec", required=True, help="JSON spec file")
    parser.add_argument("--out", required=True, help="Output XML file")
    args = parser.parse_args()
    
    with open(args.spec) as f:
        spec = json.load(f)
    
    xml = generate_scene(spec)
    
    with open(args.out, "w") as f:
        f.write(xml)
    
    print(f"Generated {args.out}")
    print(f"  {len(spec.get('layers', []))} layers")
    print(f"  {spec.get('width', 1080)}×{spec.get('height', 1920)} @ {spec.get('fps', 30)}fps")
    print(f"  {spec.get('duration_ms', 3000)}ms duration")

if __name__ == "__main__":
    main()
