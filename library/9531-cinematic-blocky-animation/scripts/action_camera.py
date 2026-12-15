"""Bake one shot, Z up. Sampled subjects use world-space bounding spheres."""
from math import cos, sin, radians, tan, sqrt, isfinite
from numbers import Real


def number(x):
    return isinstance(x, Real) and not isinstance(x, bool) and isfinite(x)


def vec(x):
    if not isinstance(x, (tuple, list)) or len(x)!=3 or not all(map(number,x)):
        raise ValueError("expected three finite coordinates")
    return x


def dot(a,b):
    return sum(i*j for i,j in zip(a,b))


def sub(a,b):
    return [i-j for i,j in zip(a,b)]


def basis(yaw,pitch):
    a,b=radians(yaw),radians(pitch)
    return [(cos(a),-sin(a),0),(sin(a)*sin(b),cos(a)*sin(b),cos(b)),
            (sin(a)*cos(b),cos(a)*cos(b),-sin(b))]


def flight(start, end, frames, *, fps=30, gravity=(0,0,-9.81)):
    """Positions from release through catch, inclusive. End is sampled at catch time."""
    vec(start)
    vec(end)
    vec(gravity)
    if type(frames)!=int or frames<1 or not number(fps) or fps<=0:
        raise ValueError("supply a positive frame interval and frame rate")
    duration=frames/fps
    points=[]
    for frame in range(frames+1):
        u=frame/frames
        points.append([(1-u)*a+u*b-.5*g*duration**2*u*(1-u)
                       for a,b,g in zip(start,end,gravity)])
    return points


def bake(rows, *, fps=30, aspect=9/16, vfov=48, safe=.86):
    """Input is contiguous. Use the returned position and look_at with the same lens."""
    if not rows or not all(map(number,(fps,aspect,vfov,safe))) or not (
            fps>0 and aspect>0 and 1<vfov<170 and 0<safe<=1):
        raise ValueError("invalid shot or lens")
    for i,row in enumerate(rows):
        if type(row["frame"])!=int or row["frame"]!=rows[0]["frame"]+i:
            raise ValueError("supply consecutive frames, one shot per bake")
        vec(row["focus"])
        if not row["keep"]:
            raise ValueError("supply at least one subject")
        for center,r in row["keep"]:
            vec(center)
            if not number(r) or r<=0:
                raise ValueError("invalid bounding radius")
        if not all(number(row.get(k,0)) for k in ("yaw","pitch","lead","distance")) or (
                abs(row.get("pitch",0))>=89 or not 0<=row.get("lead",.5)<=1 or row.get("distance",0)<0):
            raise ValueError("invalid pose")
    ty=tan(radians(vfov)/2)*safe
    tx=ty*aspect
    span=max(1,round(.085*fps))
    def smooth(values,i):
        start=max(0,i-span)
        end=min(len(rows),i+span+1)
        weights=[span+1-abs(j-i) for j in range(start,end)]
        return [dot(c,weights)/sum(weights) for c in zip(*values[start:end])]
    raw=[]
    for i,row in enumerate(rows):
        future=rows[min(i+span,len(rows)-1)]["focus"]
        raw.append([x+row.get("lead",.5)*(y-x) for x,y in zip(row["focus"],future)])
    result=[]
    for i,row in enumerate(rows):
        aim=smooth(raw,i)
        right,up,forward=basis(row.get("yaw",0),row.get("pitch",0))
        need=row.get("distance",0)
        for center,r in row["keep"]:
            delta=sub(center,aim)
            depth=dot(delta,forward)
            # Signed distance to each frustum plane must exceed the sphere radius.
            for axis,t in [(right,tx),(up,ty)]:
                need=max(need,(abs(dot(delta,axis))+r*sqrt(1+t*t))/t-depth)
            need=max(need,r-depth+.01)
        result.append((aim,forward,need))
    # Anticipate expansion, ease back later. Never smooth below required fit.
    widths=[[x[2]] for x in result]
    out=[]
    for i,(aim,forward,need) in enumerate(result):
        d=max(need,smooth(widths,i)[0])
        out.append(dict(frame=rows[i]["frame"],look_at=aim,
                        position=[v-d*f for v,f in zip(aim,forward)]))
    return out


if __name__=="__main__":
    import sys,json
    from pathlib import Path
    source,destination=map(Path,sys.argv[1:])
    result=bake(**json.loads(source.read_text(encoding="utf-8-sig")))
    destination.write_text(json.dumps(result,allow_nan=False,indent=2),encoding="utf8")
