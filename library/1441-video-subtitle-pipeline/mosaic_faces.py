#!/usr/bin/env python3
"""Blur faces in a video using MediaPipe detection + OpenCV tracking."""

import contextlib
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

os.environ["GLOG_minloglevel"] = "3"

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision


@contextlib.contextmanager
def _suppress_c_stderr():
    devnull = os.open(os.devnull, os.O_WRONLY)
    saved = os.dup(2)
    os.dup2(devnull, 2)
    os.close(devnull)
    try:
        yield
    finally:
        os.dup2(saved, 2)
        os.close(saved)


MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_full_range/float16/1/blaze_face_full_range.tflite"
MODEL_PATH = Path(__file__).parent / ".cache" / "blaze_face_full_range.tflite"


def ensure_model() -> Path:
    if not MODEL_PATH.exists():
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading face detection model...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    return MODEL_PATH


def mosaic(region: np.ndarray) -> np.ndarray:
    h, w = region.shape[:2]
    if h < 3 or w < 3:
        return region
    k = max(3, (min(h, w) // 3) | 1)
    return cv2.GaussianBlur(region, (k, k), 0)


class FaceTrack:
    """One tracked face: MediaPipe re-detects every N frames, CSRT tracks in between."""
    DETECT_INTERVAL = 8

    def __init__(self, frame: np.ndarray, x1: int, y1: int, x2: int, y2: int):
        self.bbox = (x1, y1, x2 - x1, y2 - y1)  # x,y,w,h for OpenCV
        self.tracker = cv2.TrackerMIL_create()
        self.tracker.init(frame, self.bbox)
        self.missed = 0

    def update(self, frame: np.ndarray) -> tuple[int, int, int, int] | None:
        ok, bbox = self.tracker.update(frame)
        if ok:
            self.bbox = tuple(int(v) for v in bbox)
            self.missed = 0
        else:
            self.missed += 1
        x, y, bw, bh = self.bbox
        return (x, y, x + bw, y + bh)

    def reinit(self, frame: np.ndarray, x1: int, y1: int, x2: int, y2: int):
        self.bbox = (x1, y1, x2 - x1, y2 - y1)
        self.tracker = cv2.TrackerMIL_create()
        self.tracker.init(frame, self.bbox)
        self.missed = 0


def process(input_path: Path, output_path: Path, min_confidence: float = 0.3) -> None:
    model_path = ensure_model()

    base_opts = mp_python.BaseOptions(model_asset_path=str(model_path))
    opts = vision.FaceDetectorOptions(
        base_options=base_opts,
        min_detection_confidence=min_confidence,
    )
    with _suppress_c_stderr():
        detector = vision.FaceDetector.create_from_options(opts)

    cap = cv2.VideoCapture(str(input_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    tmp = output_path.with_suffix(".tmp.mp4")
    writer = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))

    tracks: list[FaceTrack] = []
    frame_num = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_num += 1

        # Re-detect every N frames to refresh tracker positions
        if frame_num % FaceTrack.DETECT_INTERVAL == 1:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            results = detector.detect(mp_image)

            det_boxes = []
            for det in results.detections:
                bb = det.bounding_box
                x1 = max(0, bb.origin_x)
                y1 = max(0, bb.origin_y)
                x2 = min(W, bb.origin_x + bb.width)
                y2 = min(H, bb.origin_y + bb.height)
                det_boxes.append((x1, y1, x2, y2))

            # Match detections to existing tracks
            matched_tracks = set()
            matched_dets = set()
            for di, (dx1, dy1, dx2, dy2) in enumerate(det_boxes):
                dcx, dcy = (dx1 + dx2) / 2, (dy1 + dy2) / 2
                for ti, track in enumerate(tracks):
                    tx, ty, tw, th = track.bbox
                    tcx, tcy = tx + tw / 2, ty + th / 2
                    if abs(dcx - tcx) < W * 0.2 and abs(dcy - tcy) < H * 0.2:
                        track.reinit(frame, dx1, dy1, dx2, dy2)
                        matched_tracks.add(ti)
                        matched_dets.add(di)
                        break

            # New faces not matched to existing tracks
            for di, box in enumerate(det_boxes):
                if di not in matched_dets:
                    tracks.append(FaceTrack(frame, *box))

            # Remove stale tracks (missed too many times)
            tracks = [t for t in tracks if t.missed < int(fps * 2)]

        # Update all trackers and apply mosaic
        for track in tracks:
            x1, y1, x2, y2 = track.update(frame)
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(W, x2), min(H, y2)
            if x2 > x1 and y2 > y1:
                frame[y1:y2, x1:x2] = mosaic(frame[y1:y2, x1:x2])

        writer.write(frame)

        if frame_num % 150 == 0:
            pct = frame_num / total * 100 if total else 0
            print(f"  {pct:.0f}% ({frame_num}/{total})", end="\r", flush=True)

    cap.release()
    writer.release()
    with _suppress_c_stderr():
        detector.close()

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp), "-i", str(input_path),
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18",
         "-preset", "fast", "-c:a", "copy", str(output_path)],
        check=True, stderr=subprocess.DEVNULL,
    )
    tmp.unlink()
    print(f"\n  → {output_path.name}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: mosaic_faces.py <video.mp4> [output.mp4]")
        sys.exit(1)

    inp = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else inp.with_name(inp.stem + "_mosaic.mp4")
    print(f"[{inp.name}] → {out.name}")
    process(inp, out)
