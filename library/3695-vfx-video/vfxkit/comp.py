"""Composition — stacks layers, composites them per frame, encodes to MP4.

A :class:`Composition` owns the frame size / fps / duration / background and an
ordered list of layers (bottom → top). ``render_frame(t)`` composites every
active layer with its blend mode; ``save_frame`` writes a PNG (use it to eyeball
layout before a full render); ``render_video`` pipes raw RGBA frames straight
into ffmpeg → H.264 MP4.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from typing import Callable, List, Optional

import numpy as np
from PIL import Image

from .layer import Layer


def composite_over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    """Straight-alpha 'over': src on top of dst. Both (H, W, 4) float."""
    sa = src[..., 3:4]
    da = dst[..., 3:4]
    out_a = sa + da * (1 - sa)
    safe = np.where(out_a > 1e-6, out_a, 1.0)
    out_rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / safe
    out = np.empty_like(dst)
    out[..., :3] = out_rgb
    out[..., 3:4] = out_a
    return out


def _blend_color(dst_rgb, src_rgb, mode):
    if mode == "add":
        return np.clip(dst_rgb + src_rgb, 0, 1)
    if mode == "screen":
        return 1 - (1 - dst_rgb) * (1 - src_rgb)
    if mode == "multiply":
        return dst_rgb * src_rgb
    if mode == "lighten":
        return np.maximum(dst_rgb, src_rgb)
    return src_rgb  # normal


def composite(dst: np.ndarray, src: np.ndarray, mode: str = "normal") -> np.ndarray:
    """Composite ``src`` over ``dst`` using a blend ``mode`` for the color."""
    if mode == "normal":
        return composite_over(dst, src)
    blended = _blend_color(dst[..., :3], src[..., :3], mode)
    src2 = src.copy()
    src2[..., :3] = blended
    return composite_over(dst, src2)


class Composition:
    def __init__(self, width: int = 1920, height: int = 1080, fps: int = 30,
                 duration: float = 5.0, bg=(0, 0, 0, 1)):
        # H.264 (yuv420p) requires even dimensions
        self.width = int(width) - (int(width) % 2)
        self.height = int(height) - (int(height) % 2)
        self.fps = int(fps)
        self.duration = float(duration)
        # bg can be an (r,g,b[,a]) color OR a full-frame (H,W,3|4) array (e.g. a
        # generated gradient or a base image) — saves one composite vs a layer.
        self._bg = self._prep_bg(bg)
        self.layers: List[Layer] = []
        self.effects: List[Callable[[np.ndarray], np.ndarray]] = []

    def _prep_bg(self, bg) -> np.ndarray:
        arr = np.asarray(bg, dtype=np.float32)
        if arr.ndim <= 1:  # a color
            c = list(arr) + ([1.0] if arr.shape[0] == 3 else [])
            plate = np.empty((self.height, self.width, 4), dtype=np.float32)
            plate[:] = c
            return plate
        if arr.shape[2] == 3:  # RGB image -> add opaque alpha
            arr = np.concatenate([arr, np.ones((*arr.shape[:2], 1), np.float32)], axis=-1)
        return arr

    @property
    def bg(self):
        return self._bg

    @bg.setter
    def bg(self, value):
        self._bg = self._prep_bg(value)

    def add(self, layer: Layer) -> Layer:
        self.layers.append(layer)
        return layer

    def fx(self, *effects) -> "Composition":
        self.effects.extend(effects)
        return self

    @property
    def n_frames(self) -> int:
        return max(1, int(round(self.duration * self.fps)))

    def _render_single(self, t: float) -> np.ndarray:
        canvas = self._bg.copy()
        for layer in self.layers:
            if not layer.active(t):
                continue
            src = layer.render_into(self.width, self.height, t)
            if src is not None:
                canvas = composite(canvas, src, layer.blend)
        for fx in self.effects:
            canvas = fx(canvas)
        return canvas

    def render_frame(self, t: float, motion_blur: int = 0, shutter: float = 0.5) -> np.ndarray:
        """Composite all layers at time ``t`` -> float RGBA (H, W, 4).

        ``motion_blur`` >1 averages that many sub-frames across a ``shutter``
        fraction of one frame interval (true accumulation motion blur).
        """
        if motion_blur and motion_blur > 1:
            dt = shutter / self.fps
            acc = np.zeros((self.height, self.width, 4), dtype=np.float32)
            for i in range(motion_blur):
                tt = t + (i / (motion_blur - 1) - 0.5) * dt
                acc += self._render_single(max(0.0, tt))
            return acc / motion_blur
        return self._render_single(t)

    def _to_uint8(self, frame: np.ndarray) -> np.ndarray:
        return (np.clip(frame, 0, 1) * 255 + 0.5).astype(np.uint8)

    def save_frame(self, t: float, path: str, motion_blur: int = 0) -> str:
        frame = self.render_frame(t, motion_blur=motion_blur)
        Image.fromarray(self._to_uint8(frame), "RGBA").save(path)
        return path

    def render_video(self, out_path: str, *, crf: int = 18, preset: str = "medium",
                     motion_blur: int = 0, shutter: float = 0.5,
                     progress: bool = True, ffmpeg: str = "ffmpeg") -> str:
        """Render every frame and encode to an H.264 MP4 via ffmpeg (RGBA pipe)."""
        if shutil.which(ffmpeg) is None:
            raise RuntimeError("ffmpeg not found on PATH. Install it (mac: brew install ffmpeg).")
        cmd = [
            ffmpeg, "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
            "-s", f"{self.width}x{self.height}", "-r", str(self.fps), "-i", "-",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", str(crf), "-preset", preset, "-movflags", "+faststart", out_path,
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                stderr=subprocess.PIPE)
        n = self.n_frames
        try:
            for i in range(n):
                t = i / self.fps
                frame = self.render_frame(t, motion_blur=motion_blur, shutter=shutter)
                proc.stdin.write(self._to_uint8(frame).tobytes())
                if progress and (i % max(1, n // 20) == 0 or i == n - 1):
                    pct = (i + 1) / n * 100
                    sys.stderr.write(f"\r[vfxkit] rendering {i + 1}/{n}  ({pct:5.1f}%)")
                    sys.stderr.flush()
        finally:
            proc.stdin.close()
            err = proc.stderr.read().decode("utf-8", "ignore")
            rc = proc.wait()
        if progress:
            sys.stderr.write("\n")
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed (code {rc}):\n{err[-2000:]}")
        return out_path
