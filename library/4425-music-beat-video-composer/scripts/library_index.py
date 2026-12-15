from __future__ import annotations

import argparse
import concurrent.futures
from contextlib import contextmanager
import json
import math
import os
import re
import sqlite3
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from common import (
    OUTPUT_DIR_NAME,
    WORKSPACE_DIR_NAME,
    default_library_db,
    default_output_root,
    ffprobe_video_info,
    ffprobe_audio_info,
    norm_tag,
    which,
)

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".ts"}
AUDIO_EXTS = {".mp3", ".wav", ".aac", ".flac", ".m4a", ".ogg", ".wma"}
DURATION_RE = re.compile(r"(?<!\d)(\d+(?:\.\d+)?)\s*s(?:-\d+)?(?=$|[\s_\-])", re.IGNORECASE)
SPLIT_RE = re.compile(r"[\s,_，、;；|/\\\[\]【】()（）]+")
CROP_RE = re.compile(r"crop=(\d+):(\d+):(\d+):(\d+)")

# Increment this whenever the quality scan algorithm changes materially. Existing
# rows with an older version are automatically re-probed even when the video file
# itself did not change.
QUALITY_SCAN_VERSION = 3

# A border is considered "large" only when it is substantial and persistent.
# These defaults are intentionally conservative to avoid blacklisting ordinary
# dark scenes or small cinematic mattes.
BLACK_BORDER_MIN_SIDE_RATIO = 0.075
BLACK_BORDER_MIN_AXIS_RATIO = 0.16
BLACK_BORDER_REQUIRED_FRACTION = 0.60
BLACK_BORDER_SAMPLE_FPS = 5.0
BLACK_BORDER_CROP_LIMIT = 24

# A persistent top/bottom letterbox is useful in the explicit
# ``centered_widescreen`` vertical presentation when its active image is a
# reasonably large, centered widescreen panel. Other large-border layouts stay
# excluded until a presentation mode explicitly supports them.
CENTERED_WIDESCREEN_MIN_ASPECT = 1.30
CENTERED_WIDESCREEN_MIN_ACTIVE_HEIGHT_RATIO = 0.22
CENTERED_WIDESCREEN_MAX_VERTICAL_IMBALANCE_RATIO = 0.08


def parse_filename(path: Path, library_root: Path) -> dict[str, Any]:
    stem = path.stem
    desc = DURATION_RE.sub(" ", stem)
    desc = re.sub(r"\s+", " ", desc).strip(" _-")
    tokens = []
    for part in SPLIT_RE.split(desc):
        p = norm_tag(part.strip(" .-_"))
        if p and p not in tokens and not re.fullmatch(r"\d+(?:\.\d+)?", p):
            tokens.append(p)

    folder_tags: list[str] = []
    try:
        rel_parent = path.parent.relative_to(library_root)
        for part in rel_parent.parts:
            p = norm_tag(part)
            if p and p not in folder_tags and p not in {".", ".."}:
                folder_tags.append(p)
    except ValueError:
        pass

    return {
        "raw_description": desc,
        "tags": tokens,
        "folder_tags": folder_tags,
    }


def _ensure_columns(con: sqlite3.Connection) -> None:
    cols = {row[1] for row in con.execute("PRAGMA table_info(clips)")}
    wanted = {
        "width": "INTEGER NOT NULL DEFAULT 0",
        "height": "INTEGER NOT NULL DEFAULT 0",
        "is_blacklisted": "INTEGER NOT NULL DEFAULT 0",
        "blacklist_reason": "TEXT NOT NULL DEFAULT ''",
        "black_border_score": "REAL NOT NULL DEFAULT 0",
        "quality_json": "TEXT NOT NULL DEFAULT '{}'",
        "quality_scan_version": "INTEGER NOT NULL DEFAULT 0",
        "border_type": "TEXT NOT NULL DEFAULT 'none'",
        "presentation_profile": "TEXT NOT NULL DEFAULT 'standard'",
        "fullscreen_vertical_ok": "INTEGER NOT NULL DEFAULT 1",
        "widescreen_center_ok": "INTEGER NOT NULL DEFAULT 1",
    }
    for name, ddl in wanted.items():
        if name not in cols:
            con.execute(f"ALTER TABLE clips ADD COLUMN {name} {ddl}")


@contextmanager
def index_file_lock(lock_file: Path, timeout: float = 600.0):
    lock_file.parent.mkdir(parents=True, exist_ok=True)
    start_time = time.time()
    announced = False
    f = lock_file.open("a+b")
    try:
        if os.name == "nt":
            import msvcrt
            while True:
                try:
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except (OSError, IOError):
                    if not announced:
                        print(
                            f"[MBVC] Another process is indexing this library. Waiting for lock on {lock_file.name}...",
                            file=sys.stderr,
                        )
                        announced = True
                    if time.time() - start_time > timeout:
                        raise TimeoutError(f"Timed out after {timeout}s waiting for indexing lock: {lock_file}")
                    time.sleep(0.5)
        else:
            import fcntl
            while True:
                try:
                    fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except (BlockingIOError, OSError, IOError):
                    if not announced:
                        print(
                            f"[MBVC] Another process is indexing this library. Waiting for lock on {lock_file.name}...",
                            file=sys.stderr,
                        )
                        announced = True
                    if time.time() - start_time > timeout:
                        raise TimeoutError(f"Timed out after {timeout}s waiting for indexing lock: {lock_file}")
                    time.sleep(0.5)

        f.seek(0)
        f.truncate(0)
        f.write(f"pid={os.getpid()}\n".encode("utf-8"))
        f.flush()
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        except Exception:
            pass
        f.close()


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path, timeout=60.0)
    con.execute("PRAGMA busy_timeout=60000")
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS clips (
            id INTEGER PRIMARY KEY,
            path TEXT NOT NULL UNIQUE,
            library_root TEXT NOT NULL,
            filename TEXT NOT NULL,
            raw_description TEXT NOT NULL,
            duration REAL NOT NULL,
            size INTEGER NOT NULL,
            mtime_ns INTEGER NOT NULL,
            tags_json TEXT NOT NULL,
            folder_tags_json TEXT NOT NULL,
            width INTEGER NOT NULL DEFAULT 0,
            height INTEGER NOT NULL DEFAULT 0,
            is_blacklisted INTEGER NOT NULL DEFAULT 0,
            blacklist_reason TEXT NOT NULL DEFAULT '',
            black_border_score REAL NOT NULL DEFAULT 0,
            quality_json TEXT NOT NULL DEFAULT '{}',
            quality_scan_version INTEGER NOT NULL DEFAULT 0,
            border_type TEXT NOT NULL DEFAULT 'none',
            presentation_profile TEXT NOT NULL DEFAULT 'standard',
            fullscreen_vertical_ok INTEGER NOT NULL DEFAULT 1,
            widescreen_center_ok INTEGER NOT NULL DEFAULT 1,
            updated_at REAL NOT NULL
        )
        """
    )
    _ensure_columns(con)
    con.execute("CREATE INDEX IF NOT EXISTS idx_clips_library_root ON clips(library_root)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_clips_blacklisted ON clips(library_root,is_blacklisted)")
    con.execute(
        "CREATE INDEX IF NOT EXISTS idx_clips_presentation "
        "ON clips(library_root,fullscreen_vertical_ok,widescreen_center_ok)"
    )
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS audio_tracks (
            id INTEGER PRIMARY KEY,
            path TEXT NOT NULL UNIQUE,
            library_root TEXT NOT NULL,
            filename TEXT NOT NULL,
            duration REAL NOT NULL,
            size INTEGER NOT NULL,
            mtime_ns INTEGER NOT NULL,
            sample_rate INTEGER NOT NULL DEFAULT 44100,
            channels INTEGER NOT NULL DEFAULT 2,
            updated_at REAL NOT NULL
        )
        """
    )
    con.execute("CREATE INDEX IF NOT EXISTS idx_audio_tracks_library_root ON audio_tracks(library_root)")
    con.commit()
    return con


def _median_crop(samples: list[dict[str, Any]]) -> dict[str, int] | None:
    if not samples:
        return None
    return {
        key: int(round(statistics.median(float(s[key]) for s in samples)))
        for key in ("w", "h", "x", "y")
    }


def detect_large_black_borders(path: Path, width: int, height: int, duration: float) -> dict[str, Any]:
    """Detect persistent large letterbox/pillarbox borders with FFmpeg cropdetect.

    The detector samples most of the clip, requires the same border orientation on
    a majority of sampled frames, and only blacklists when both sides on an axis are
    large. This is deliberately stricter than a single-frame cropdetect result so a
    dark scene does not get mistaken for a black-framed source. Detection and
    presentation policy are separate: a regular centered letterbox is not
    automatically a permanent blacklist entry.
    """
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        return {"scanned": False, "error": "ffmpeg not found", "persistent_large_borders": False, "score": 0.0}
    if width <= 0 or height <= 0 or duration <= 0:
        return {"scanned": False, "error": "invalid video geometry", "persistent_large_borders": False, "score": 0.0}

    skip = min(0.12, max(0.0, duration * 0.06))
    span = max(0.15, duration - 2.0 * skip)
    vf = (
        f"fps={BLACK_BORDER_SAMPLE_FPS:g},"
        f"cropdetect=limit={BLACK_BORDER_CROP_LIMIT}:round=2:reset=1"
    )
    cmd = [
        ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "info",
        "-ss", f"{skip:.5f}", "-i", str(path), "-t", f"{span:.5f}",
        "-vf", vf, "-an", "-sn", "-f", "null", "-",
    ]
    try:
        cp = subprocess.run(
            cmd,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=max(20.0, min(90.0, duration * 8.0 + 10.0)),
        )
    except Exception as exc:
        return {"scanned": False, "error": str(exc), "persistent_large_borders": False, "score": 0.0}
    if cp.returncode != 0:
        tail = (cp.stderr or "").strip().splitlines()[-3:]
        return {
            "scanned": False,
            "error": "FFmpeg cropdetect failed: " + " | ".join(tail),
            "persistent_large_borders": False,
            "score": 0.0,
        }

    crops: list[dict[str, Any]] = []
    for m in CROP_RE.finditer(cp.stderr or ""):
        cw, ch, x, y = (int(m.group(i)) for i in range(1, 5))
        # Ignore impossible values from decoder/filter startup noise.
        if cw <= 0 or ch <= 0 or x < 0 or y < 0 or x + cw > width + 4 or y + ch > height + 4:
            continue
        left = max(0, x)
        top = max(0, y)
        right = max(0, width - (x + cw))
        bottom = max(0, height - (y + ch))
        vertical_removed = (top + bottom) / float(height)
        horizontal_removed = (left + right) / float(width)
        vertical = (
            top / float(height) >= BLACK_BORDER_MIN_SIDE_RATIO
            and bottom / float(height) >= BLACK_BORDER_MIN_SIDE_RATIO
            and vertical_removed >= BLACK_BORDER_MIN_AXIS_RATIO
        )
        horizontal = (
            left / float(width) >= BLACK_BORDER_MIN_SIDE_RATIO
            and right / float(width) >= BLACK_BORDER_MIN_SIDE_RATIO
            and horizontal_removed >= BLACK_BORDER_MIN_AXIS_RATIO
        )
        crops.append({
            "w": cw, "h": ch, "x": x, "y": y,
            "left": left, "right": right, "top": top, "bottom": bottom,
            "vertical_removed_ratio": round(vertical_removed, 5),
            "horizontal_removed_ratio": round(horizontal_removed, 5),
            "vertical_large": vertical,
            "horizontal_large": horizontal,
        })

    if not crops:
        return {
            "scanned": True,
            "sample_count": 0,
            "persistent_large_borders": False,
            "score": 0.0,
            "reason": "no_cropdetect_samples",
        }

    required = max(2, int(math.ceil(len(crops) * BLACK_BORDER_REQUIRED_FRACTION)))
    v_samples = [s for s in crops if s["vertical_large"]]
    h_samples = [s for s in crops if s["horizontal_large"]]
    vertical_blacklisted = len(v_samples) >= required
    horizontal_blacklisted = len(h_samples) >= required
    persistent_large_borders = vertical_blacklisted or horizontal_blacklisted

    dominant: list[dict[str, Any]] = []
    orientation = None
    if vertical_blacklisted and horizontal_blacklisted:
        v_score = statistics.median(s["vertical_removed_ratio"] for s in v_samples)
        h_score = statistics.median(s["horizontal_removed_ratio"] for s in h_samples)
        if v_score >= h_score:
            dominant, orientation = v_samples, "letterbox_top_bottom"
        else:
            dominant, orientation = h_samples, "pillarbox_left_right"
    elif vertical_blacklisted:
        dominant, orientation = v_samples, "letterbox_top_bottom"
    elif horizontal_blacklisted:
        dominant, orientation = h_samples, "pillarbox_left_right"

    if dominant:
        ratio_key = "vertical_removed_ratio" if orientation == "letterbox_top_bottom" else "horizontal_removed_ratio"
        score = float(statistics.median(float(s[ratio_key]) for s in dominant))
        crop = _median_crop(dominant)
    else:
        score = 0.0
        crop = _median_crop(crops)

    return {
        "scanned": True,
        "sample_count": len(crops),
        "required_consistent_samples": required,
        "vertical_large_samples": len(v_samples),
        "horizontal_large_samples": len(h_samples),
        "persistent_large_borders": bool(persistent_large_borders),
        "orientation": orientation,
        "score": round(score, 5),
        "median_crop": crop,
        "thresholds": {
            "min_each_side_ratio": BLACK_BORDER_MIN_SIDE_RATIO,
            "min_axis_removed_ratio": BLACK_BORDER_MIN_AXIS_RATIO,
            "required_fraction": BLACK_BORDER_REQUIRED_FRACTION,
        },
    }


def classify_presentation(quality: dict[str, Any], width: int, height: int) -> dict[str, Any]:
    """Map detected border geometry to mode-specific eligibility.

    Normal sources are eligible for both vertical presentation modes. A
    symmetric, adequately sized top/bottom letterbox with a widescreen active
    image is preserved for centered-widescreen mode and excluded only from
    fullscreen vertical mode. Unsupported or malformed persistent borders stay
    hard-blacklisted.
    """
    if not bool(quality.get("persistent_large_borders")):
        return {
            "border_type": "none",
            "presentation_profile": "standard",
            "fullscreen_vertical_ok": True,
            "widescreen_center_ok": True,
            "is_blacklisted": False,
            "blacklist_reason": "",
        }

    border_type = str(quality.get("orientation") or "unknown")
    crop = quality.get("median_crop")
    centered_ok = False
    active_aspect = 0.0
    active_height_ratio = 0.0
    vertical_imbalance_ratio = 1.0
    if border_type == "letterbox_top_bottom" and isinstance(crop, dict) and width > 0 and height > 0:
        try:
            cw = int(crop["w"])
            ch = int(crop["h"])
            y = int(crop["y"])
            bottom = max(0, height - (y + ch))
            active_aspect = cw / float(ch) if ch > 0 else 0.0
            active_height_ratio = ch / float(height)
            vertical_imbalance_ratio = abs(y - bottom) / float(height)
            centered_ok = (
                cw > 0
                and ch > 0
                and active_aspect >= CENTERED_WIDESCREEN_MIN_ASPECT
                and active_height_ratio >= CENTERED_WIDESCREEN_MIN_ACTIVE_HEIGHT_RATIO
                and vertical_imbalance_ratio <= CENTERED_WIDESCREEN_MAX_VERTICAL_IMBALANCE_RATIO
            )
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            centered_ok = False

    quality["presentation_metrics"] = {
        "active_aspect_ratio": round(active_aspect, 5),
        "active_height_ratio": round(active_height_ratio, 5),
        "vertical_imbalance_ratio": round(vertical_imbalance_ratio, 5),
    }
    if centered_ok:
        return {
            "border_type": border_type,
            "presentation_profile": "widescreen_center_only",
            "fullscreen_vertical_ok": False,
            "widescreen_center_ok": True,
            "is_blacklisted": False,
            "blacklist_reason": "",
        }
    return {
        "border_type": border_type,
        "presentation_profile": "blacklisted_malformed_frame",
        "fullscreen_vertical_ok": False,
        "widescreen_center_ok": False,
        "is_blacklisted": True,
        "blacklist_reason": "malformed_frame_layout",
    }


def probe_audio_one(path: Path, library_root: Path) -> dict[str, Any]:
    st = path.stat()
    info = ffprobe_audio_info(path)
    return {
        "path": str(path.resolve()),
        "library_root": str(library_root.resolve()),
        "filename": path.name,
        "duration": float(info.get("duration") or 0.0),
        "size": int(st.st_size),
        "mtime_ns": int(st.st_mtime_ns),
        "sample_rate": int(info.get("sample_rate") or 44100),
        "channels": int(info.get("channels") or 2),
        "updated_at": time.time(),
    }


def probe_one(path: Path, library_root: Path) -> dict[str, Any]:
    st = path.stat()
    parsed = parse_filename(path, library_root)
    info = ffprobe_video_info(path)
    duration = float(info["duration"])
    width = int(info.get("width") or 0)
    height = int(info.get("height") or 0)
    quality = detect_large_black_borders(path, width, height, duration)
    presentation = classify_presentation(quality, width, height)
    quality["presentation"] = presentation
    blacklisted = bool(presentation["is_blacklisted"])
    return {
        "path": str(path.resolve()),
        "library_root": str(library_root.resolve()),
        "filename": path.name,
        "raw_description": parsed["raw_description"],
        "duration": duration,
        "size": int(st.st_size),
        "mtime_ns": int(st.st_mtime_ns),
        "tags_json": json.dumps(parsed["tags"], ensure_ascii=False),
        "folder_tags_json": json.dumps(parsed["folder_tags"], ensure_ascii=False),
        "width": width,
        "height": height,
        "is_blacklisted": 1 if blacklisted else 0,
        "blacklist_reason": str(presentation["blacklist_reason"]),
        "black_border_score": float(quality.get("score") or 0.0),
        "quality_json": json.dumps(quality, ensure_ascii=False),
        "quality_scan_version": QUALITY_SCAN_VERSION,
        "border_type": str(presentation["border_type"]),
        "presentation_profile": str(presentation["presentation_profile"]),
        "fullscreen_vertical_ok": 1 if presentation["fullscreen_vertical_ok"] else 0,
        "widescreen_center_ok": 1 if presentation["widescreen_center_ok"] else 0,
        "updated_at": time.time(),
    }


def _write_quality_reports(con: sqlite3.Connection, root: Path, db_path: Path) -> tuple[str | None, str | None]:
    rows = list(con.execute(
        """
        SELECT filename,path,width,height,black_border_score,border_type,quality_json
        FROM clips
        WHERE library_root=? AND is_blacklisted=1
        ORDER BY filename
        """,
        (str(root),),
    ))
    report = db_path.with_suffix(db_path.suffix + ".blacklisted.txt")
    if not rows:
        report.unlink(missing_ok=True)
        blacklist_report = None
    else:
        lines = [
            "The following clips were blacklisted because their persistent border/frame layout is malformed or unsupported.",
            "They are excluded from every current presentation mode.",
            "",
        ]
        for filename, path_text, width, height, score, border_type, quality_json in rows:
            try:
                q = json.loads(quality_json)
                crop = q.get("median_crop")
            except Exception:
                crop = None
            lines.append(
                f"{filename}\t{width}x{height}\tblack_ratio={float(score):.3f}\t{border_type}\tcrop={crop}\t{path_text}"
            )
        report.write_text("\n".join(lines) + "\n", encoding="utf-8")
        blacklist_report = str(report)

    center_rows = list(con.execute(
        """
        SELECT filename,path,width,height,black_border_score,border_type,quality_json
        FROM clips
        WHERE library_root=? AND presentation_profile='widescreen_center_only'
        ORDER BY filename
        """,
        (str(root),),
    ))
    presentation_report = db_path.with_suffix(db_path.suffix + ".presentation.txt")
    if not center_rows:
        presentation_report.unlink(missing_ok=True)
        center_report = None
    else:
        lines = [
            "The following clips are excluded from fullscreen vertical edits but available in centered-widescreen vertical mode.",
            "Their detected active crop is reused to avoid double letterboxing.",
            "",
        ]
        for filename, path_text, width, height, score, border_type, quality_json in center_rows:
            try:
                q = json.loads(quality_json)
                crop = q.get("median_crop")
            except Exception:
                crop = None
            lines.append(
                f"{filename}\t{width}x{height}\tblack_ratio={float(score):.3f}\t{border_type}\tcrop={crop}\t{path_text}"
            )
        presentation_report.write_text("\n".join(lines) + "\n", encoding="utf-8")
        center_report = str(presentation_report)
    return blacklist_report, center_report


def scan_library(library: str | Path, db: str | Path, workers: int = 4, force: bool = False) -> dict[str, Any]:
    root = Path(library).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    db_path = Path(db).expanduser().resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = db_path.parent / ".index.lock"

    with index_file_lock(lock_path):
        con = connect(db_path)
        try:
            output_root = default_output_root(root).expanduser().resolve()

            def is_inside_output_root(path: Path) -> bool:
                # Always reserve the skill's own workspace and output directory names
                # anywhere beneath the material library, even if the current process
                # CWD differs from the library root during a later rescan.
                try:
                    relative_parts = path.relative_to(root).parts
                except ValueError:
                    relative_parts = path.parts
                reserved = {WORKSPACE_DIR_NAME, OUTPUT_DIR_NAME, "MBVC_output"}
                if any(part in reserved for part in relative_parts):
                    return True
                try:
                    path.resolve().relative_to(output_root)
                    return True
                except ValueError:
                    return False

            # Never feed this skill's own rendered results back into the material
            # library. The default <library>/mbvc-output directory and the
            # <library>/.mbvc workspace are inside the recursive scan root and must
            # be explicitly excluded. The same rule also protects a persisted custom
            # output root when it lives under the material library.
            files = sorted(
                p for p in root.rglob("*")
                if p.is_file() and p.suffix.lower() in VIDEO_EXTS and not is_inside_output_root(p)
            )
            existing = {
                row[0]: (row[1], row[2], row[3])
                for row in con.execute(
                    "SELECT path,size,mtime_ns,quality_scan_version FROM clips WHERE library_root=?",
                    (str(root),),
                )
            }
            seen = {str(p.resolve()) for p in files}
            to_probe: list[Path] = []
            skipped = 0
            for p in files:
                key = str(p.resolve())
                st = p.stat()
                old = existing.get(key)
                if (
                    not force
                    and old
                    and int(old[0]) == st.st_size
                    and int(old[1]) == st.st_mtime_ns
                    and int(old[2] or 0) >= QUALITY_SCAN_VERSION
                ):
                    skipped += 1
                else:
                    to_probe.append(p)

            rows: list[dict[str, Any]] = []
            errors: list[tuple[str, str]] = []
            if to_probe:
                with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
                    futs = {ex.submit(probe_one, p, root): p for p in to_probe}
                    for fut in concurrent.futures.as_completed(futs):
                        p = futs[fut]
                        try:
                            rows.append(fut.result())
                        except Exception as exc:
                            errors.append((str(p), str(exc)))

            with con:
                for row in rows:
                    con.execute(
                        """
                        INSERT INTO clips(
                            path,library_root,filename,raw_description,duration,size,mtime_ns,tags_json,folder_tags_json,
                            width,height,is_blacklisted,blacklist_reason,black_border_score,quality_json,quality_scan_version,
                            border_type,presentation_profile,fullscreen_vertical_ok,widescreen_center_ok,updated_at
                        )
                        VALUES(
                            :path,:library_root,:filename,:raw_description,:duration,:size,:mtime_ns,:tags_json,:folder_tags_json,
                            :width,:height,:is_blacklisted,:blacklist_reason,:black_border_score,:quality_json,:quality_scan_version,
                            :border_type,:presentation_profile,:fullscreen_vertical_ok,:widescreen_center_ok,:updated_at
                        )
                        ON CONFLICT(path) DO UPDATE SET
                          library_root=excluded.library_root,
                          filename=excluded.filename,
                          raw_description=excluded.raw_description,
                          duration=excluded.duration,
                          size=excluded.size,
                          mtime_ns=excluded.mtime_ns,
                          tags_json=excluded.tags_json,
                          folder_tags_json=excluded.folder_tags_json,
                          width=excluded.width,
                          height=excluded.height,
                          is_blacklisted=excluded.is_blacklisted,
                          blacklist_reason=excluded.blacklist_reason,
                          black_border_score=excluded.black_border_score,
                          quality_json=excluded.quality_json,
                          quality_scan_version=excluded.quality_scan_version,
                          border_type=excluded.border_type,
                          presentation_profile=excluded.presentation_profile,
                          fullscreen_vertical_ok=excluded.fullscreen_vertical_ok,
                          widescreen_center_ok=excluded.widescreen_center_ok,
                          updated_at=excluded.updated_at
                        """,
                        row,
                    )
                for path_text in set(existing) - seen:
                    con.execute("DELETE FROM clips WHERE path=?", (path_text,))

            # 扫描并索引素材库中的音频/配乐文件，将真实物理时长及采样率写入 audio_tracks 表
            audio_files = sorted(
                p for p in root.rglob("*")
                if p.is_file() and p.suffix.lower() in AUDIO_EXTS and not is_inside_output_root(p)
            )
            existing_audio = {
                row[0]: (row[1], row[2])
                for row in con.execute(
                    "SELECT path,size,mtime_ns FROM audio_tracks WHERE library_root=?",
                    (str(root),),
                )
            }
            seen_audio = {str(p.resolve()) for p in audio_files}
            to_probe_audio: list[Path] = []
            skipped_audio = 0
            for p in audio_files:
                key = str(p.resolve())
                st = p.stat()
                old = existing_audio.get(key)
                if (
                    not force
                    and old
                    and int(old[0]) == st.st_size
                    and int(old[1]) == st.st_mtime_ns
                ):
                    skipped_audio += 1
                else:
                    to_probe_audio.append(p)

            audio_rows: list[dict[str, Any]] = []
            if to_probe_audio:
                with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
                    futs = {ex.submit(probe_audio_one, p, root): p for p in to_probe_audio}
                    for fut in concurrent.futures.as_completed(futs):
                        p = futs[fut]
                        try:
                            audio_rows.append(fut.result())
                        except Exception as exc:
                            errors.append((str(p), f"Audio probe error: {exc}"))

            with con:
                for arow in audio_rows:
                    con.execute(
                        """
                        INSERT INTO audio_tracks(
                            path,library_root,filename,duration,size,mtime_ns,sample_rate,channels,updated_at
                        )
                        VALUES(
                            :path,:library_root,:filename,:duration,:size,:mtime_ns,:sample_rate,:channels,:updated_at
                        )
                        ON CONFLICT(path) DO UPDATE SET
                          library_root=excluded.library_root,
                          filename=excluded.filename,
                          duration=excluded.duration,
                          size=excluded.size,
                          mtime_ns=excluded.mtime_ns,
                          sample_rate=excluded.sample_rate,
                          channels=excluded.channels,
                          updated_at=excluded.updated_at
                        """,
                        arow,
                    )
                for path_text in set(existing_audio) - seen_audio:
                    con.execute("DELETE FROM audio_tracks WHERE path=?", (path_text,))

            audio_total = int(con.execute("SELECT COUNT(*) FROM audio_tracks WHERE library_root=?", (str(root),)).fetchone()[0])
            total = int(con.execute("SELECT COUNT(*) FROM clips WHERE library_root=?", (str(root),)).fetchone()[0])
            blacklisted = int(con.execute(
                "SELECT COUNT(*) FROM clips WHERE library_root=? AND is_blacklisted=1",
                (str(root),),
            ).fetchone()[0])
            persistent_large_borders = int(con.execute(
                "SELECT COUNT(*) FROM clips WHERE library_root=? AND border_type<>'none'",
                (str(root),),
            ).fetchone()[0])
            centered_only = int(con.execute(
                "SELECT COUNT(*) FROM clips WHERE library_root=? AND presentation_profile='widescreen_center_only'",
                (str(root),),
            ).fetchone()[0])
            fullscreen_vertical = int(con.execute(
                "SELECT COUNT(*) FROM clips WHERE library_root=? AND is_blacklisted=0 AND fullscreen_vertical_ok=1",
                (str(root),),
            ).fetchone()[0])
            centered_widescreen = int(con.execute(
                "SELECT COUNT(*) FROM clips WHERE library_root=? AND is_blacklisted=0 AND widescreen_center_ok=1",
                (str(root),),
            ).fetchone()[0])
            quality_scan_errors = int(con.execute(
                "SELECT COUNT(*) FROM clips WHERE library_root=? AND quality_json LIKE '%\"error\"%'",
                (str(root),),
            ).fetchone()[0])
            report_path, presentation_report_path = _write_quality_reports(con, root, db_path)
            from collections import Counter
            tag_counter = Counter()
            for (tags_payload,) in con.execute("SELECT tags_json FROM clips WHERE library_root=? AND is_blacklisted=0", (str(root),)):
                try:
                    for t in json.loads(tags_payload):
                        if t and len(t.strip()) > 0:
                            tag_counter[t.strip()] += 1
                except Exception:
                    pass
            top_tags = dict(tag_counter.most_common(35))
        finally:
            con.close()

    if errors:
        err_path = db_path.with_suffix(db_path.suffix + ".errors.txt")
        err_path.write_text("\n".join(f"{p}\t{e}" for p, e in errors), encoding="utf-8")

    return {
        "total": total,
        "usable": max(0, total - blacklisted),
        "usable_fullscreen_vertical": fullscreen_vertical,
        "usable_centered_widescreen_vertical": centered_widescreen,
        "centered_widescreen_only": centered_only,
        "top_tags": top_tags,
        "persistent_large_black_borders": persistent_large_borders,
        "blacklisted_malformed_frame_layout": blacklisted,
        "blacklisted_large_black_borders": blacklisted,
        "blacklist_report": report_path,
        "presentation_report": presentation_report_path,
        "updated": len(rows),
        "skipped": skipped,
        "errors": len(errors),
        "quality_scan_errors": quality_scan_errors,
        "audio_tracks_total": audio_total,
        "quality_scan_version": QUALITY_SCAN_VERSION,
    }


def load_clips(db: str | Path) -> list[dict[str, Any]]:
    con = sqlite3.connect(Path(db))
    con.row_factory = sqlite3.Row
    rows = []
    for r in con.execute("SELECT * FROM clips ORDER BY id"):
        d = dict(r)
        d["tags"] = json.loads(d.pop("tags_json"))
        d["folder_tags"] = json.loads(d.pop("folder_tags_json"))
        try:
            d["quality"] = json.loads(d.pop("quality_json"))
        except Exception:
            d["quality"] = {}
            d.pop("quality_json", None)
        d["is_blacklisted"] = bool(d.get("is_blacklisted"))
        d["fullscreen_vertical_ok"] = bool(d.get("fullscreen_vertical_ok", 1))
        d["widescreen_center_ok"] = bool(d.get("widescreen_center_ok", 1))
        rows.append(d)
    con.close()
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True)
    ap.add_argument("--db", default=None, help="Path to SQLite database (defaults to <library>/.mbvc/library.sqlite3)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    db_path = args.db
    if not db_path:
        db_path = str(default_library_db(args.library))
    stats = scan_library(args.library, db_path, args.workers, args.force)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0 if stats["errors"] == 0 else 3


if __name__ == "__main__":
    raise SystemExit(main())
