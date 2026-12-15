"""Shape-preserving camera rails for staged Z-up shots. Keep authored frame times."""
import math


def camera_keys(shot):
    keys = shot['camera']
    mode = shot.get('cameraPath')
    if not mode:
        yield from keys
        return
    if mode not in ('carry', 'settle') or len(keys) < 2:
        raise ValueError('Camera rail requires a mode and at least two poses')
    # Use continuous azimuth and log magnification so arcs keep their radius
    # and long dollies do not spend most of the move near one framing.
    poses = []
    for key in keys:
        target = key['target']
        x, y, z = (a-b for a, b in zip(key['position'], target))
        radius = math.hypot(x, y, z)
        if math.hypot(x, y) <= radius * 1e-6:
            raise ValueError('Add an off-axis pose to avoid the tracking pole')
        yaw = math.atan2(y, x)
        if poses:
            last = poses[-1][3]
            yaw = last + math.remainder(yaw-last, math.tau)
        lens = math.log(key['lens'])
        poses.append([*target, yaw, math.atan2(z, math.hypot(x, y)),
                      lens-math.log(radius), lens, key['daylight']])
    times = [key['frame'] for key in keys]
    gaps = [b-a for a, b in zip(times, times[1:])]
    if min(gaps) < 1:
        raise ValueError('Order camera keys by frame')
    slopes = [[(b-a)/gap for a, b in zip(left, right)]
              for left, right, gap in zip(poses, poses[1:], gaps)]

    def tangent(i, j):
        if i == 0 or i == len(poses)-1:
            return slopes[0 if i == 0 else -1][j] if mode == 'carry' else 0
        a, b = slopes[i-1][j], slopes[i][j]
        return 2*a*b/(a+b) if a*b > 0 else 0

    for i, gap in enumerate(gaps):
        yield keys[i]
        for offset in range(1, gap):
            t = offset/gap
            u = 1-t
            values = [a + (b-a)*t*t*(3-2*t) + gap*t*u*(u*tangent(i,j)-t*tangent(i+1,j))
                      for j, (a,b) in enumerate(zip(poses[i], poses[i+1]))]
            x, y, z, yaw, pitch, size, lens, light = values
            r = math.exp(lens-size)
            h = r*math.cos(pitch)
            yield dict(frame=times[i]+offset, target=[x,y,z], lens=math.exp(lens),
                       position=[x+h*math.cos(yaw), y+h*math.sin(yaw), z+r*math.sin(pitch)],
                       daylight=light)
    yield keys[-1]
