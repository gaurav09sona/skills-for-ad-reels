"""V5 character registry and deterministic facial controls, independent of renderer."""
import json
from copy import deepcopy
from math import isfinite
from pathlib import Path

ASSETS=Path(__file__).resolve().parents[1]/"assets/character-v5"
FEATURES=json.loads((ASSETS/"features.json").read_text(encoding="utf-8"))
HAIR=json.loads((ASSETS/"hair.json").read_text(encoding="utf-8"))
REGISTRY={item["id"]:item for item in json.loads((ASSETS/"registry.json").read_text(encoding="utf-8"))["characters"]}
SCHEMA=json.loads((ASSETS/"face-dna.schema.json").read_text(encoding="utf-8"))
POSES=FEATURES["expressions"]


def bounded(value,lo,hi):
    return min(hi,max(lo,value))


def identity(value):
    """Load a registered ID or a complete project-local DNA JSON object."""
    if value in REGISTRY:
        return deepcopy(REGISTRY[value])
    return json.loads(Path(value).read_text(encoding="utf-8-sig"))


def check_identity(dna):
    errors=[]
    if not isinstance(dna,dict):
        return ["identity must be an object"]
    for key,rule in SCHEMA.get("properties",{}).items():
        value=dna.get(key)
        kind=rule.get("type")
        valid=(isinstance(value,str) and bool(value.strip())) if kind=="string" else (
            type(value) in (float,int) and isfinite(value) and rule["minimum"]<=value<=rule["maximum"]) if kind=="number" else isinstance(value,dict)
        if not valid or ("enum" in rule and value not in rule["enum"]):
            errors.append(f"{key} is missing or invalid")
        elif rule.get("pattern"):
            import re
            if not re.fullmatch(rule["pattern"],value):
                errors.append(f"{key} has an invalid format")
    for field,group in (("eyeShape","eyes"),("eyebrowShape","brows"),("mouthShape","mouths")):
        if isinstance(dna.get(field),str) and dna[field] not in FEATURES[group]:
            errors.append(f"{field} is not in the feature catalog")
    if dna.get("hairstyleId") not in HAIR["male"]+HAIR["female"]:
        errors.append("unknown hairstyleId")
    for field,lo,hi in (("height",.60,1.27),("shoulders",.62,1.28),("limbLength",.76,1.32),("stance",-20,20)):
        value=dna.get("body",{}).get(field) if isinstance(dna.get("body"),dict) else None
        if type(value) not in (int,float) or not lo<=value<=hi:
            errors.append(f"body.{field} out of range")
    body=dna.get("body",{})
    if isinstance(body,dict):
        import re
        for key in ("top","lower","hairColor"):
            if not re.fullmatch(r"#[0-9A-Fa-f]{6}",str(body.get(key,""))):
                errors.append(f"body.{key} must be an RGB hex color")
        if body.get("outfit") not in {"jacket","tunic","overalls","dress","apron","cardigan","full_shirt","hoodie"}:
            errors.append("unknown body.outfit")
    return errors


def eased(t):
    t=bounded(t,0,1)
    return t*t*(3-2*t)


def pose_weights(timeline,frame):
    """Blend adjacent expression keys in absolute frame space."""
    if not timeline:
        return {"neutral":1.0}
    before=after=timeline[0]
    for key in timeline:
        after=key
        if frame<=key[0]:
            break
        before=key
    if before[0]==after[0]:
        return {before[1]:before[2],"neutral":1-before[2]} if before[1]!="neutral" else {"neutral":1.0}
    fraction=eased((frame-before[0])/(after[0]-before[0]))
    result={"neutral":0.0}
    for (_,name,intensity),scale in ((before,1-fraction),(after,fraction)):
        result[name]=result.get(name,0)+intensity*scale
        result["neutral"]+=(1-intensity)*scale
    return {name:weight for name,weight in result.items() if weight>1e-8}


def sample(timeline,frame,*,blinks=(),gaze=None,pupil=1.0,eyelids=(1.0,1.0),brows=(0.0,0.0),brow_angle=(0.0,0.0),brow_arch=(0.0,0.0),brow_scale=(1.0,1.0),mouth_opening=1.0,mouth_curvature=0.0):
    """Evaluate weighted expressions and overrides for one arbitrary frame."""
    weights=pose_weights(timeline,frame)
    active=[(POSES[name],weight) for name,weight in weights.items()]
    def mean(field):
        return sum(p[field]*w for p,w in active)
    def vector(field,n):
        return tuple(sum(p[field][i]*w for p,w in active) for i in range(n))
    blink=[0.,0.]
    for center,duration,sides in blinks:
        if duration<=0:
            raise ValueError("blink duration must be positive")
        strength=eased(1-abs(frame-center)/duration)
        for i in sides:
            blink[i]=max(blink[i],strength)
    p_open=vector("openness",2)
    fx={}
    for pose,weight in active:
        for effect in pose["effects"]:
            fx[effect]=fx.get(effect,0)+weight
    return dict(active=active,eye=tuple((1-blink[i])*p_open[i]*eyelids[i] for i in range(2)),
                gaze=vector("gaze",2) if gaze is None else tuple(bounded(v,-1,1) for v in gaze),
                pupil=bounded(mean("pupil")*pupil,.26,1.42),blink=tuple(blink),
                brow=tuple(v+brows[i] for i,v in enumerate(vector("brow",2))),
                angle=tuple(v+brow_angle[i] for i,v in enumerate(vector("angle",2))),
                arch=tuple(mean("arch")+value for value in brow_arch),brow_scale=brow_scale,
                head=vector("head",3),fx=fx,mouth_opening=mouth_opening,mouth_curvature=mouth_curvature)


def look_at(target_head_local):
    """Resolve a head-local target; Blender face forward is -Y."""
    x,y,z=target_head_local
    depth=max(.18,-y)
    return (bounded(x/depth,-1,1),bounded(-z/depth,-1,1))
