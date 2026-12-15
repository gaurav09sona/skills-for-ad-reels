"""Motion that is computed, not hand-keyed: one gravity for every object, a soft floor that pushes back,
squash that follows the impact, and a list of contact times the sound design can land on.

Plain Python (no numpy), so the same file works inside Blender and in a build script. Units are metres and
seconds. Typical use in a film's scene.py:

    from motion import Track, drop, events_json
    ball = drop(t_land=3.2, height=2.5)          # Track: ball.z(t), ball.squash(t), ball.contacts
    events_json('assets/events.json', ball=ball)  # film.js reads it and puts a 'thud' on each contact

and in the pose function:  ob.location.z = ball.z(t) + r;  ob.scale = squash_scale(ball.squash(t))
"""
import json, math

G = 16.0            # one gravity for the whole film; real 9.8 reads floaty at toy scale, 16 reads snappy
TAU = math.pi * 2


# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, u): return a + (b - a) * u
def smooth(a, b, x): u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u)


def tail(u, k=4.0):
    """Long-tail ease out: most of the move early, a slow settle. k=7.2 puts 80 % of the travel in the first fifth."""
    return 1 - (1 - clamp(u)) ** k


def out_back(u, s=1.7):
    u = clamp(u) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def spring(t, freq=3.2, damp=4.5):
    """Damped jiggle after a hit at t=0: 0 before, then a decaying sine. Multiply by an amplitude."""
    return 0.0 if t <= 0 else math.exp(-damp * t) * math.sin(TAU * freq * t)


def hermite(t, t0, t1, p0, p1, v0, v1):
    """Move from p0 to p1 between t0 and t1 with chosen start/end speeds, so a cut can land mid-motion."""
    u = clamp((t - t0) / (t1 - t0)); d = t1 - t0
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * d * v0
            + (-2 * u ** 3 + 3 * u ** 2) * p1 + (u ** 3 - u ** 2) * d * v1)


def mix(a, b, u):
    """lerp that also works on (nested) tuples, e.g. a camera key ((pos), (look))."""
    if isinstance(a, (tuple, list)): return tuple(mix(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


def path(keys, t, ease=tail):
    """keys = [(t, value), ...] with value a number or a (nested) tuple; eased per segment."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            return mix(a, b, u)
    return keys[-1][1]


# ------------------------------------------------------------------ sampled tracks
class Track:
    """A motion sampled at a fine step, read back at any time (frames and motion-blur sub-frames alike)."""

    def __init__(self, t0, dt, zs, ss, contacts):
        self.t0, self.dt, self._z, self._s, self.contacts = t0, dt, zs, ss, contacts

    def _at(self, arr, t):
        x = (t - self.t0) / self.dt
        if x <= 0: return arr[0]
        i = int(x)
        if i >= len(arr) - 1: return arr[-1]
        return lerp(arr[i], arr[i + 1], x - i)

    def z(self, t): return self._at(self._z, t)
    def squash(self, t): return self._at(self._s, t)


def floor_force(pen, v, stiff=1.43, lam=0.02, damp=47.0):
    """Push-back of a soft floor (a cushion, a gummy bed): stiffens fast as the object sinks, damped, never pulls."""
    if pen <= 0: return 0.0
    return max(stiff * (math.exp(min(pen / lam, 30)) - 1) - damp * v, 0.0)


def drop(t_land, height, t_end=None, kicks=(), stiff=1.43, lam=0.02, damp=47.0, squash_freq=3.3, squash_damp=0.14,
         squash_gain=0.56, stretch=0.2, dt=1 / 2400):
    """Fall from `height` (bottom of the object above the floor) so the first touch is exactly at t_land, then
    sink, rebound and settle on a soft floor. Squash is a damped spring kicked by the floor's deceleration, so a
    harder landing squashes more and wobbles longer. kicks = [(t, upward speed), ...] pops it up again (a shockwave,
    a tap). Returns a Track; contacts = [(time, impact speed), ...] for the sound."""
    t0 = t_land - math.sqrt(2 * height / G)
    t_end = t_end if t_end is not None else t_land + 4.0
    z, v, s, sv, ki = height, 0.0, 0.0, 0.0, 0
    w = TAU * squash_freq
    zs, ss, contacts, touching = [], [], [], False
    kicks = sorted(kicks)
    n = int((t_end - t0) / dt) + 1
    for i in range(n):
        t = t0 + i * dt
        if ki < len(kicks) and t >= kicks[ki][0]:
            v = kicks[ki][1]; ki += 1
        f = floor_force(-z, v, stiff, lam, damp)
        if z < 0 and not touching:
            contacts.append((round(t, 4), round(abs(v), 3))); touching = True
        if z >= 0.004: touching = False
        sa = -w * w * s - 2 * squash_damp * w * sv - squash_gain * ((f - G) if z < 0 else 0.0)
        v += (-G + f) * dt; z += v * dt
        sv += sa * dt; s += sv * dt
        zs.append(z); ss.append(max(-0.42, min(0.35, s)))
    # one frame of stretch just before the first touch reads as speed
    if contacts and stretch:
        tc = contacts[0][0]
        for i in range(n):
            t = t0 + i * dt
            if tc - 0.08 < t < tc:
                ss[i] += stretch * math.exp(-((t - (tc - 1 / 24)) / 0.022) ** 2)
    return Track(t0, dt, zs, ss, contacts)


def squash_scale(s, base=(1.0, 1.0, 1.0)):
    """Volume-keeping scale from a squash value: s>0 flattens (wider, shorter), s<0 stretches."""
    sz = 1 - s; sx = 1 / math.sqrt(max(sz, 0.2))
    return (base[0] * sx, base[1] * sx, base[2] * sz)


def projectile(p0, v0, t0, t):
    """Ballistic point under the same gravity (z up): for things tossed, flicked or knocked off."""
    dt = max(0.0, t - t0)
    return (p0[0] + v0[0] * dt, p0[1] + v0[1] * dt, p0[2] + v0[2] * dt - 0.5 * G * dt * dt)


def land_time(z0, vz, z_floor=0.0):
    """When a projectile thrown up at vz from z0 comes down to z_floor."""
    return (vz + math.sqrt(vz * vz + 2 * G * (z0 - z_floor))) / G


def stagger(i, start, gap=0.06, jitter=0.0, seed=7):
    """Start time of item i in a cascade; a small fixed jitter keeps a row of drops from looking mechanical."""
    j = ((math.sin(i * 12.9898 + seed) * 43758.5453) % 1 - 0.5) * 2 * jitter
    return start + i * gap + j


# ------------------------------------------------------------------ events for the sound
def events_json(path, **tracks):
    """Write every contact as {name: [[time, speed], ...]}. film.js reads this and places impacts on the exact
    frame of the hit, with gain from the speed, instead of guessing the time by eye."""
    data = {k: [list(c) for c in (v.contacts if isinstance(v, Track) else v)] for k, v in tracks.items()}
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, indent=1)
    return data


def gain_for(speed, lo=1.0, hi=8.0, g_lo=0.08, g_hi=0.3):
    """Map an impact speed to an sfx gain: soft touches quiet, hard hits loud."""
    return lerp(g_lo, g_hi, clamp((speed - lo) / (hi - lo)))
