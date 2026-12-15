"""Physics & math simulation — compute trajectories first, animate later.

This is the "先用 Python 算，再做动画" core. Each solver integrates an ODE with
``scipy.integrate.solve_ivp`` (or evaluates a closed form) on a uniform time
grid and returns an :class:`Interp` you can sample at *any* time ``t`` — so the
renderer (vfxkit comp at fps N, or Manim) just asks "where is everything at
t?" and draws it.

All solvers return ``(interp, meta)`` where ``meta`` holds constants the
renderer needs (lengths, scale hints, etc.).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Tuple

import numpy as np
from scipy.integrate import solve_ivp


class Interp:
    """Sample a state array ``Y`` (shape ``(N, D)``) on time grid ``t`` (N,).

    ``interp(time)`` returns the linearly interpolated D-vector. ``time`` may be
    a scalar or an array; out-of-range clamps to the ends.
    """

    def __init__(self, t: np.ndarray, Y: np.ndarray):
        self.t = np.asarray(t, dtype=float)
        self.Y = np.asarray(Y, dtype=float)
        if self.Y.ndim == 1:
            self.Y = self.Y[:, None]

    def __call__(self, time):
        cols = [np.interp(time, self.t, self.Y[:, d]) for d in range(self.Y.shape[1])]
        out = np.stack(cols, axis=-1)
        return out

    @property
    def t_end(self) -> float:
        return float(self.t[-1])


def _grid(duration: float, fps: int) -> np.ndarray:
    n = max(2, int(round(duration * fps)) + 1)
    return np.linspace(0.0, duration, n)


# --- double pendulum -----------------------------------------------------

def double_pendulum(duration: float = 12.0, fps: int = 60, *,
                    l1: float = 1.0, l2: float = 1.0, m1: float = 1.0, m2: float = 1.0,
                    g: float = 9.81, theta1: float = 120.0, theta2: float = -10.0,
                    omega1: float = 0.0, omega2: float = 0.0,
                    solve_fps: int = 240) -> Tuple[Interp, Dict]:
    """Chaotic double pendulum. Angles in **degrees** (from vertical).

    Returns an :class:`Interp` over state ``[th1, w1, th2, w2]`` plus ``meta``
    with ``l1, l2`` so the renderer can place the bobs::

        x1 =  l1*sin(th1);            y1 = -l1*cos(th1)
        x2 = x1 + l2*sin(th2);        y2 = y1 - l2*cos(th2)
    """
    th1, th2 = np.deg2rad(theta1), np.deg2rad(theta2)

    def deriv(t, y):
        a1, w1, a2, w2 = y
        d = a1 - a2
        cs, sn = np.cos(d), np.sin(d)
        denom = (2 * m1 + m2 - m2 * np.cos(2 * d))
        dw1 = (-g * (2 * m1 + m2) * np.sin(a1) - m2 * g * np.sin(a1 - 2 * a2)
               - 2 * sn * m2 * (w2 * w2 * l2 + w1 * w1 * l1 * cs)) / (l1 * denom)
        dw2 = (2 * sn * (w1 * w1 * l1 * (m1 + m2) + g * (m1 + m2) * np.cos(a1)
               + w2 * w2 * l2 * m2 * cs)) / (l2 * denom)
        return [w1, dw1, w2, dw2]

    t_solve = _grid(duration, solve_fps)
    sol = solve_ivp(deriv, (0, duration), [th1, omega1, th2, omega2],
                    t_eval=t_solve, method="DOP853", rtol=1e-9, atol=1e-9)
    interp = Interp(sol.t, sol.y.T)
    meta = {"l1": l1, "l2": l2, "m1": m1, "m2": m2, "reach": l1 + l2}
    return interp, meta


# --- damped spring (harmonic oscillator) --------------------------------

def damped_spring(duration: float = 4.0, fps: int = 60, *, x0: float = 1.0,
                  v0: float = 0.0, zeta: float = 0.15, omega: float = 6.0) -> Tuple[Interp, Dict]:
    """Closed-form damped harmonic oscillator. State = [x, v]."""
    t = _grid(duration, fps)
    if zeta < 1:
        wd = omega * np.sqrt(1 - zeta ** 2)
        env = np.exp(-zeta * omega * t)
        A = x0
        B = (v0 + zeta * omega * x0) / wd
        x = env * (A * np.cos(wd * t) + B * np.sin(wd * t))
        v = np.gradient(x, t)
    else:
        env = np.exp(-omega * t)
        x = env * (x0 + (v0 + omega * x0) * t)
        v = np.gradient(x, t)
    return Interp(t, np.stack([x, v], axis=1)), {"omega": omega, "zeta": zeta}


# --- projectile with drag ------------------------------------------------

def projectile(duration: float = 3.0, fps: int = 60, *, speed: float = 18.0,
               angle: float = 55.0, g: float = 9.81, drag: float = 0.05) -> Tuple[Interp, Dict]:
    """Projectile with quadratic air drag. State = [x, y, vx, vy]."""
    a = np.deg2rad(angle)
    v = [0.0, 0.0, speed * np.cos(a), speed * np.sin(a)]

    def deriv(t, s):
        x, y, vx, vy = s
        sp = np.hypot(vx, vy)
        return [vx, vy, -drag * sp * vx, -g - drag * sp * vy]

    def hit_ground(t, s):
        return s[1]
    hit_ground.terminal = True
    hit_ground.direction = -1

    t = _grid(duration, fps)
    sol = solve_ivp(deriv, (0, duration), v, t_eval=t, events=hit_ground, rtol=1e-8, atol=1e-8)
    return Interp(sol.t, sol.y.T), {"g": g}


# --- N-body gravity ------------------------------------------------------

def n_body(duration: float = 12.0, fps: int = 60, *, bodies=None, G: float = 1.0,
           soft: float = 0.05) -> Tuple[Interp, Dict]:
    """N-body gravity. ``bodies`` = list of dicts {m, x, y, vx, vy}.

    State is flattened ``[x0,y0,...,vx0,vy0,...]``; ``meta['n']`` is body count
    and ``meta['mass']`` the masses (for drawing radii).
    """
    if bodies is None:  # a stable-ish 3-body figure-eight-ish seed
        bodies = [
            {"m": 1.0, "x": -1.0, "y": 0.0, "vx": 0.30, "vy": 0.15},
            {"m": 1.0, "x": 1.0, "y": 0.0, "vx": 0.30, "vy": 0.15},
            {"m": 1.0, "x": 0.0, "y": 0.0, "vx": -0.60, "vy": -0.30},
        ]
    n = len(bodies)
    m = np.array([b["m"] for b in bodies])
    pos0 = np.array([[b["x"], b["y"]] for b in bodies]).reshape(-1)
    vel0 = np.array([[b["vx"], b["vy"]] for b in bodies]).reshape(-1)
    y0 = np.concatenate([pos0, vel0])

    def deriv(t, y):
        pos = y[:2 * n].reshape(n, 2)
        vel = y[2 * n:].reshape(n, 2)
        acc = np.zeros((n, 2))
        for i in range(n):
            diff = pos - pos[i]
            dist2 = (diff ** 2).sum(axis=1) + soft ** 2
            inv = G * m / dist2 ** 1.5
            inv[i] = 0
            acc[i] = (diff * inv[:, None]).sum(axis=0)
        return np.concatenate([vel.reshape(-1), acc.reshape(-1)])

    t = _grid(duration, fps)
    sol = solve_ivp(deriv, (0, duration), y0, t_eval=t, method="DOP853", rtol=1e-9, atol=1e-9)
    return Interp(sol.t, sol.y.T), {"n": n, "mass": m}


# --- Lorenz attractor ----------------------------------------------------

def lorenz(duration: float = 20.0, fps: int = 60, *, sigma: float = 10.0,
           rho: float = 28.0, beta: float = 8 / 3, xyz0=(1.0, 1.0, 1.0)) -> Tuple[Interp, Dict]:
    """Lorenz attractor (chaotic 3D). State = [x, y, z]."""
    def deriv(t, s):
        x, y, z = s
        return [sigma * (y - x), x * (rho - z) - y, x * y - beta * z]
    t = _grid(duration, fps)
    sol = solve_ivp(deriv, (0, duration), list(xyz0), t_eval=t, method="DOP853", rtol=1e-9, atol=1e-9)
    return Interp(sol.t, sol.y.T), {"sigma": sigma, "rho": rho, "beta": beta}


# --- 1D wave on a string -------------------------------------------------

def wave_string(duration: float = 6.0, fps: int = 60, *, n: int = 200, c: float = 1.0,
                length: float = 1.0, pluck: float = 0.4) -> Tuple[Interp, Dict]:
    """Vibrating string (1D wave eq), fixed ends. State = displacement of ``n`` points."""
    dx = length / (n - 1)
    x = np.linspace(0, length, n)
    u = np.where(x < pluck, x / pluck, (length - x) / (length - pluck)) * 0.2

    def deriv(t, y):
        u_, v_ = y[:n], y[n:]
        lap = np.zeros_like(u_)
        lap[1:-1] = (u_[2:] - 2 * u_[1:-1] + u_[:-2]) / dx ** 2
        a = c ** 2 * lap
        a[0] = a[-1] = 0
        return np.concatenate([v_, a])

    t = _grid(duration, fps)
    sol = solve_ivp(deriv, (0, duration), np.concatenate([u, np.zeros(n)]),
                    t_eval=t, method="RK45", rtol=1e-6, atol=1e-8)
    return Interp(sol.t, sol.y[:n].T), {"x": x, "n": n, "length": length}
