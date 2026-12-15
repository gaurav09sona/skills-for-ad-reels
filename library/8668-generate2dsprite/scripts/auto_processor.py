#!/usr/bin/env python3
"""
Sprite Forge - Web Edition
Image/video sprite processing with web UI
"""
import os, sys, time, json, shutil, argparse, math, threading, re, subprocess, zipfile, io as _io, tempfile
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import numpy as np
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

sys.path.insert(0, str(Path(__file__).parent))
from generate2dsprite import remove_bg_magenta, split_grid, compose_sheet, save_transparent_gif, build_prompt, TARGET_MODES, NPC_ROLES, FRAME_LABELS, GRID_SHAPES
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
WATCH_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.mp4', '.mov', '.avi', '.webm', '.gif'}
PROCESS_CONFIG = {"threshold":100,"edge_threshold":150,"fit_scale":0.85,"trim_border":4,"edge_clean_depth":3,"align":"bottom","shared_scale":True,"component_mode":"largest","component_padding":0,"min_component_area":1,"edge_touch_margin":0,"duration":200,"cell_size":96}
VIDEO_EXTENSIONS = {'.mp4', '.mov', '.avi', '.webm'}

MIME_TYPES = {
    '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
    '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
    '.gif': 'image/gif', '.webp': 'image/webp', '.bmp': 'image/bmp',
    '.ico': 'image/x-icon', '.svg': 'image/svg+xml', '.txt': 'text/plain; charset=utf-8',
    '.mp4': 'video/mp4', '.mov': 'video/quicktime', '.avi': 'video/x-msvideo',
}


def detect_grid_size(image: Image.Image):
    from generate2dsprite import _detect_bg_color
    bg_r, bg_g, bg_b = _detect_bg_color(image)
    rgb = np.array(image.convert("RGB")).astype(np.float64)
    r, g, b = rgb[:,:,0], rgb[:,:,1], rgb[:,:,2]
    dist = np.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)
    content = dist >= 100
    h, w = content.shape
    row_proj = content.sum(axis=1)
    col_proj = content.sum(axis=0)

    def count_peaks(proj):
        max_val = proj.max()
        if max_val < 1: return 0
        threshold = max(max_val * 0.05, 5.0)
        peaks = 0; in_peak = False
        for v in proj:
            if v > threshold:
                if not in_peak:
                    peaks += 1
                    in_peak = True
            else:
                in_peak = False
        return peaks

    def count_gaps(proj):
        max_val = proj.max()
        if max_val < 1: return 0
        threshold = max(max_val * 0.05, 5.0)
        min_gap = max(5, len(proj) // 80)
        gaps = 0; in_gap = False; cur = 0
        for v in proj:
            if v <= threshold:
                cur += 1
                if not in_gap: in_gap = True
            else:
                if in_gap and cur >= min_gap: gaps += 1
                in_gap = False; cur = 0
        if in_gap and cur >= min_gap: gaps += 1
        return gaps

    row_peaks = count_peaks(row_proj)
    col_peaks = count_peaks(col_proj)
    row_gaps = count_gaps(row_proj)
    col_gaps = count_gaps(col_proj)

    rows = row_peaks if row_peaks > 0 else max(1, row_gaps + 1)
    cols = col_peaks if col_peaks > 0 else max(1, col_gaps + 1)

    if rows * cols <= 1 and (h > 800 or w > 800):
        rows, cols = 4, 4

    return (rows, cols)


def process_image(image_path: Path, output_dir: Path, config: dict, mode: str = "auto"):
    timestamp = datetime.now().strftime("%m%d_%H%M%S")
    folder_name = f"{image_path.stem}_{timestamp}"
    out = output_dir / folder_name
    out.mkdir(parents=True, exist_ok=True)

    raw = Image.open(image_path).convert("RGBA")
    raw.save(out / "raw.png")

    if mode == "anim":
        rows, cols = 4, 4
    else:
        rows, cols = detect_grid_size(raw)

    cleaned = remove_bg_magenta(raw.copy(), config["threshold"], config["edge_threshold"], config.get("_spill", True))
    cleaned.save(out / "clean.png")

    if rows == 4 and cols == 4:
        cell_size = config.get("cell_size", 96)
        frames, _ = split_grid(raw, rows, cols, cell_size,
            config["threshold"], config["edge_threshold"],
            fit_scale=config["fit_scale"], trim_border_px=config["trim_border"],
            edge_clean_depth=config["edge_clean_depth"], align=config["align"],
            shared_scale=config["shared_scale"], component_mode=config["component_mode"],
            component_padding=config["component_padding"], min_component_area=config["min_component_area"],
            edge_touch_margin=config["edge_touch_margin"])

        total_frames = rows * cols
        frames_dir = out / "frames"; frames_dir.mkdir(exist_ok=True)
        directions = ["down","left","right","up"]
        labels = [f"{d}-{i}" for d in directions for i in range(1,5)]
        for label, frame in zip(labels, frames):
            frame.save(frames_dir / f"{label}.png")

        sheet = compose_sheet(frames, rows, cols, cell_size)
        sheet.save(out / "sheet.png")

        strips_dir = out / "strips"; strips_dir.mkdir(exist_ok=True)
        gifs_dir = out / "gifs"; gifs_dir.mkdir(exist_ok=True)
        for row_idx, direction in enumerate(directions):
            row_frames = frames[row_idx * cols : (row_idx + 1) * cols]
            compose_sheet(row_frames, 1, cols, cell_size).save(strips_dir / f"{direction}-strip.png")
            save_transparent_gif(row_frames, gifs_dir / f"{direction}.gif", config["duration"])
    elif rows >= 1 and cols >= 1 and (rows > 1 or cols > 1):
        cell_size = config.get("cell_size", 96)
        frames, _ = split_grid(raw, rows, cols, cell_size,
            config["threshold"], config["edge_threshold"],
            fit_scale=config["fit_scale"], trim_border_px=config["trim_border"],
            edge_clean_depth=config["edge_clean_depth"], align=config["align"],
            shared_scale=config["shared_scale"], component_mode=config["component_mode"],
            component_padding=config["component_padding"], min_component_area=config["min_component_area"],
            edge_touch_margin=config["edge_touch_margin"])

        total_frames = rows * cols
        frames_dir = out / "frames"; frames_dir.mkdir(exist_ok=True)
        for i, frame in enumerate(frames):
            frame.save(frames_dir / f"frame-{i+1}.png")
        sheet = compose_sheet(frames, rows, cols, cell_size)
        sheet.save(out / "sheet.png")
    else:
        total_frames = 0

    meta = {"source_file":image_path.name,"processed_at":datetime.now().isoformat(),"grid":f"{rows}x{cols}",
            "cell_size":config.get("cell_size", 96),"total_frames":total_frames,"config":config}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return out


def process_image_with_grid(image_path: Path, output_dir: Path, config: dict, rows: int, cols: int):
    timestamp = datetime.now().strftime("%m%d_%H%M%S")
    folder_name = f"{image_path.stem}_{timestamp}"
    out = output_dir / folder_name
    out.mkdir(parents=True, exist_ok=True)

    raw = Image.open(image_path).convert("RGBA")
    raw.save(out / "raw.png")
    cleaned = remove_bg_magenta(raw.copy(), config["threshold"], config["edge_threshold"], config.get("_spill", True))
    cleaned.save(out / "clean.png")

    cell_size = config.get("cell_size", 96)
    frames, _ = split_grid(raw, rows, cols, cell_size,
        config["threshold"], config["edge_threshold"],
        fit_scale=config["fit_scale"], trim_border_px=config["trim_border"],
        edge_clean_depth=config["edge_clean_depth"], align=config["align"],
        shared_scale=config["shared_scale"], component_mode=config["component_mode"],
        component_padding=config["component_padding"], min_component_area=config["min_component_area"],
        edge_touch_margin=config["edge_touch_margin"])

    total_frames = rows * cols
    frames_dir = out / "frames"; frames_dir.mkdir(exist_ok=True)

    if rows == 4 and cols == 4:
        directions = ["down","left","right","up"]
        labels = [f"{d}-{i}" for d in directions for i in range(1,5)]
        for label, frame in zip(labels, frames):
            frame.save(frames_dir / f"{label}.png")
        sheet = compose_sheet(frames, rows, cols, cell_size)
        sheet.save(out / "sheet.png")
        strips_dir = out / "strips"; strips_dir.mkdir(exist_ok=True)
        gifs_dir = out / "gifs"; gifs_dir.mkdir(exist_ok=True)
        for row_idx, direction in enumerate(directions):
            row_frames = frames[row_idx * cols : (row_idx + 1) * cols]
            compose_sheet(row_frames, 1, cols, cell_size).save(strips_dir / f"{direction}-strip.png")
            save_transparent_gif(row_frames, gifs_dir / f"{direction}.gif", config["duration"])
    else:
        for i, frame in enumerate(frames):
            frame.save(frames_dir / f"frame-{i+1}.png")
        sheet = compose_sheet(frames, rows, cols, cell_size)
        sheet.save(out / "sheet.png")

    meta = {"source_file":image_path.name,"processed_at":datetime.now().isoformat(),"grid":f"{rows}x{cols}",
            "cell_size":cell_size,"total_frames":total_frames,"mode":"manual","config":config}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return out


def find_ffmpeg():
    import shutil as _shutil
    path = _shutil.which("ffmpeg")
    if path: return path
    local = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    if local.exists():
        for f in local.rglob("ffmpeg.exe"):
            return str(f)
    for p in ["C:/ffmpeg/bin/ffmpeg.exe", "C:/Program Files/ffmpeg/bin/ffmpeg.exe"]:
        if Path(p).exists(): return p
    return "ffmpeg"


def extract_video_frames(video_path: Path, fps: int = 8, max_frames: int = 16):
    ffmpeg_path = find_ffmpeg()
    tmp_dir = Path(tempfile.mkdtemp())
    out_pattern = str((tmp_dir / "frame_%04d.png").as_posix())
    try:
        cmd = [
            ffmpeg_path, "-hide_banner", "-loglevel", "error",
            "-i", str(video_path.as_posix()),
            "-vf", f"fps={fps}",
            "-frames:v", str(max_frames),
            "-fps_mode", "vfr",
            "-y", out_pattern
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace")
        if result.returncode != 0:
            raise Exception(f"ffmpeg error: {result.stderr[:500]}")

        frame_files = sorted(tmp_dir.glob("frame_*.png"))
        if not frame_files:
            raise Exception("No frames extracted from video")
        frames = []
        for f in frame_files:
            try:
                img = Image.open(f)
                img.load()
                frames.append(img)
            except Exception:
                continue
        if not frames:
            raise Exception("Failed to load extracted frames")
        return frames
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def process_video(video_path: Path, output_dir: Path, config: dict, fps: int = 8, max_frames: int = 16):
    timestamp = datetime.now().strftime("%m%d_%H%M%S")
    folder_name = f"{video_path.stem}_{timestamp}"
    out = output_dir / folder_name
    out.mkdir(parents=True, exist_ok=True)

    raw_frames = extract_video_frames(video_path, fps, max_frames)
    num_frames = len(raw_frames)

    cleaned_frames = []
    for frame in raw_frames:
        rgba = frame.convert("RGBA") if frame.mode != "RGBA" else frame.copy()
        cleaned = remove_bg_magenta(rgba, config["threshold"], config["edge_threshold"], config.get("_spill", True))
        cleaned_frames.append(cleaned)

    grid_w = min(4, num_frames)
    grid_h = math.ceil(num_frames / grid_w)

    cell_w = max(f.width for f in cleaned_frames)
    cell_h = max(f.height for f in cleaned_frames)

    raw_sheet = Image.new("RGBA", (grid_w * cell_w, grid_h * cell_h), (255, 0, 255, 255))
    for i, frame in enumerate(raw_frames):
        row, col = divmod(i, grid_w)
        frame_rgba = frame.convert("RGBA") if frame.mode != "RGBA" else frame.copy()
        raw_sheet.paste(frame_rgba, (col * cell_w, row * cell_h))
    raw_sheet.save(out / "raw.png")

    clean_sheet = Image.new("RGBA", (grid_w * cell_w, grid_h * cell_h), (255, 0, 255, 255))
    for i, frame in enumerate(cleaned_frames):
        row, col = divmod(i, grid_w)
        clean_sheet.paste(frame, (col * cell_w, row * cell_h), frame)
    clean_sheet.save(out / "clean.png")

    cell_size = config.get("cell_size", 96)
    split_rows, split_cols = grid_h, grid_w
    split_frames, _ = split_grid(clean_sheet, split_rows, split_cols, cell_size,
        config["threshold"], config["edge_threshold"],
        fit_scale=config["fit_scale"], trim_border_px=config["trim_border"],
        edge_clean_depth=config["edge_clean_depth"], align=config["align"],
        shared_scale=config["shared_scale"], component_mode=config["component_mode"],
        component_padding=config["component_padding"], min_component_area=config["min_component_area"],
        edge_touch_margin=config["edge_touch_margin"])

    frames_dir = out / "frames"; frames_dir.mkdir(exist_ok=True)

    if split_rows == 4 and split_cols == 4:
        directions = ["down","left","right","up"]
        labels_list = [f"{d}-{i}" for d in directions for i in range(1,5)]
        for label, frame in zip(labels_list, split_frames):
            frame.save(frames_dir / f"{label}.png")
        out_sheet = compose_sheet(split_frames, split_rows, split_cols, cell_size)
        out_sheet.save(out / "sheet.png")
        strips_dir = out / "strips"; strips_dir.mkdir(exist_ok=True)
        gifs_dir = out / "gifs"; gifs_dir.mkdir(exist_ok=True)
        for row_idx, direction in enumerate(directions):
            row_frames = split_frames[row_idx * split_cols : (row_idx + 1) * split_cols]
            compose_sheet(row_frames, 1, split_cols, cell_size).save(strips_dir / f"{direction}-strip.png")
            save_transparent_gif(row_frames, gifs_dir / f"{direction}.gif", config["duration"])
    else:
        for i, frame in enumerate(split_frames):
            frame.save(frames_dir / f"frame-{i+1}.png")
        out_sheet = compose_sheet(split_frames, split_rows, split_cols, cell_size)
        out_sheet.save(out / "sheet.png")

    meta = {"source_file":video_path.name,"processed_at":datetime.now().isoformat(),
            "grid":f"{split_rows}x{split_cols}","cell_size":cell_size,
            "total_frames":len(split_frames),"source":"video","fps":fps,
            "extracted_frames":num_frames,"config":config}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return out


def _nat_key(s):
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', s)]


def scan_output(output_dir: Path, mode: str):
    heroes = []
    if not output_dir.exists(): return heroes
    for entry in sorted(output_dir.iterdir()):
        if not entry.is_dir(): continue
        name = entry.name
        source = name; total_frames = 0; grid_info = ""; prompt_text = ""
        mp = entry / "meta.json"
        if mp.exists():
            try:
                meta = json.loads(mp.read_text(encoding="utf-8"))
                source = meta.get("source_file", name)
                total_frames = meta.get("total_frames", 0)
                grid_info = meta.get("grid", "")
                prompt_text = meta.get("prompt", "")
            except Exception: pass
        if not prompt_text:
            ptxt = entry / "prompt-used.txt"
            if ptxt.exists():
                try: prompt_text = ptxt.read_text(encoding="utf-8").strip()
                except Exception: pass
        if not prompt_text:
            pj = entry / "pipeline-meta.json"
            if pj.exists():
                try:
                    pm = json.loads(pj.read_text(encoding="utf-8"))
                    prompt_text = pm.get("prompt", "")
                except Exception: pass
        frame_list = []
        frames_dir = entry / "frames"
        if frames_dir.exists():
            for f in sorted(frames_dir.iterdir(), key=lambda x: _nat_key(x.name)):
                if f.is_file() and f.suffix == '.png':
                    frame_list.append(f.name)
        gif_list = []
        gifs_dir = entry / "gifs"
        if gifs_dir.exists():
            for f in sorted(gifs_dir.iterdir(), key=lambda x: _nat_key(x.name)):
                if f.is_file() and f.suffix == '.gif':
                    gif_list.append(f.name)
        strip_list = []
        strips_dir = entry / "strips"
        if strips_dir.exists():
            for f in sorted(strips_dir.iterdir(), key=lambda x: _nat_key(x.name)):
                if f.is_file() and f.suffix == '.png':
                    strip_list.append(f.name)
        heroes.append({
            "name": name, "sourceFile": source, "dir": str(entry.relative_to(BASE_DIR)).replace("\\", "/"),
            "type": mode, "totalFrames": total_frames, "grid": grid_info,
            "prompt": prompt_text,
            "hasRaw": (entry / "raw.png").exists(),
            "hasClean": (entry / "clean.png").exists(),
            "hasFrames": frames_dir.exists(),
            "hasGifs": gifs_dir.exists(),
            "hasStrips": strips_dir.exists(),
            "hasSheet": (entry / "sheet.png").exists(),
            "frameFiles": frame_list,
            "gifFiles": gif_list,
            "stripFiles": strip_list,
            "mtime": int(entry.stat().st_mtime * 1000),
        })
    heroes.sort(key=lambda h: h["mtime"], reverse=True)
    return heroes


def write_data_js():
    data = {"anim": scan_output(BASE_DIR / "output-1", "anim"), "static": scan_output(BASE_DIR / "output-0", "static")}
    (BASE_DIR / "data.js").write_text(f"window.heroesData = {json.dumps(data, indent=2, ensure_ascii=False)};", encoding="utf-8")


def process_existing(input_dir: Path, output_dir: Path, processed_dir: Path, config: dict, mode: str = "auto"):
    if not input_dir.exists(): return
    files = [f for f in input_dir.iterdir() if f.is_file() and f.suffix.lower() in WATCH_EXTENSIONS and ".processed" not in str(f)]
    if not files: return
    for fp in files:
        try:
            if fp.suffix.lower() in VIDEO_EXTENSIONS:
                process_video(fp, output_dir, config)
            else:
                process_image(fp, output_dir, config, mode)
            processed_dir.mkdir(parents=True, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            shutil.move(str(fp), str(processed_dir / f"{fp.stem}_{ts}{fp.suffix}"))
        except Exception as e:
            print(f"   [ERROR] {e}")
            import traceback; traceback.print_exc()
    write_data_js()


def check_grid_override():
    path = BASE_DIR / "grid-override.json"
    if not path.exists(): return
    try:
        override = json.loads(path.read_text(encoding="utf-8"))
        raw_path = Path(override["source"])
        rows = int(override["rows"]); cols = int(override["cols"])
        output_dir = Path(override["output_dir"])
        if not raw_path.exists(): path.unlink(); return
        output_dir.mkdir(parents=True, exist_ok=True)
        process_image_with_grid(raw_path, output_dir, PROCESS_CONFIG, rows, cols)
        inp_dir = raw_path.parent
        proc_dir = inp_dir / ".processed"
        proc_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.move(str(raw_path), str(proc_dir / f"{raw_path.stem}_{ts}{raw_path.suffix}"))
        write_data_js(); path.unlink()
    except Exception as e:
        print(f"   [ERROR] grid override: {e}")
        import traceback; traceback.print_exc()
        try: path.unlink()
        except: pass


def parse_multipart(body, boundary):
    parts = {}
    boundary_bytes = boundary.encode()
    sep = b'--' + boundary_bytes
    chunks = body.split(sep)
    for chunk in chunks:
        if chunk == b'' or chunk.strip() == b'--': continue
        chunk = chunk.strip()
        if chunk.startswith(b'--'): continue
        if b'\r\n\r\n' not in chunk: continue
        header_part, content = chunk.split(b'\r\n\r\n', 1)
        if content.endswith(b'\r\n'): content = content[:-2]
        headers_str = header_part.decode('utf-8', errors='replace')
        name_match = re.search(r'name="([^"]*)"', headers_str)
        filename_match = re.search(r'filename="([^"]*)"', headers_str)
        if not name_match: continue
        name = name_match.group(1)
        if filename_match:
            parts[name] = {'filename': filename_match.group(1), 'data': content}
        else:
            parts[name] = content.decode('utf-8', errors='replace')
    return parts


class SpriteForgeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/" or path == "/index.html":
            self._serve_file(BASE_DIR / "index.html")
        elif path == "/data.js":
            self._serve_file(BASE_DIR / "data.js")
        elif path == "/api/ping":
            self._send_json({"ok": True, "version": "2.0"})
        elif path == "/download":
            self._handle_download(parse_qs(parsed.query))
        elif path == "/api/prompt-options":
            self._handle_prompt_options()
        elif path == "/api/build-prompt":
            self._handle_build_prompt(parse_qs(parsed.query))
        elif path == "/api/full-gif":
            self._handle_full_gif(parse_qs(parsed.query))
        else:
            rel = path.lstrip("/")
            file_path = BASE_DIR / rel
            if file_path.exists() and file_path.is_file():
                self._serve_file(file_path)
            else:
                self._send_404()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/upload": self._handle_upload()
        elif path == "/upload-video": self._handle_video_upload()
        elif path == "/save-grid": self._handle_save_grid()
        elif path == "/api/delete": self._handle_delete()
        elif path == "/api/delete-file": self._handle_delete_file()
        elif path == "/api/rename": self._handle_rename()
        elif path == "/api/reprocess": self._handle_reprocess()
        else: self._send_404()

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors_headers()
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def _cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')

    def _serve_file(self, file_path: Path):
        try:
            ext = file_path.suffix.lower()
            mime = MIME_TYPES.get(ext, 'application/octet-stream')
            data = file_path.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(data)))
            self._cors_headers()
            self.end_headers()
            self.wfile.write(data)
        except Exception:
            self._send_404()

    def _send_404(self):
        self.send_response(404)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'Not Found')

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def _read_multipart(self):
        content_type = self.headers.get('Content-Type', '')
        if 'multipart/form-data' not in content_type:
            return None, "Expected multipart/form-data"
        boundary_match = re.search(r'boundary=(.+?)(?:;|$)', content_type)
        if not boundary_match:
            return None, "No boundary"
        boundary = boundary_match.group(1).strip()
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)
        return parse_multipart(body, boundary), None

    def _handle_upload(self):
        try:
            parts, err = self._read_multipart()
            if err: self._send_json({"error": err}, 400); return
            if 'file' not in parts or not isinstance(parts['file'], dict):
                self._send_json({"error": "No file"}, 400); return

            file_info = parts['file']
            mode = parts.get('mode', 'static')
            if isinstance(mode, dict): mode = 'static'
            cell_size_raw = parts.get('cell_size', '96')
            if isinstance(cell_size_raw, dict): cell_size_raw = '96'
            cell_size = max(16, min(1240, int(cell_size_raw)))

            bg_threshold_raw = parts.get('bg_threshold', '100')
            if isinstance(bg_threshold_raw, dict): bg_threshold_raw = '100'
            bg_threshold = max(10, min(300, int(bg_threshold_raw)))

            bg_feather_raw = parts.get('bg_feather', '3')
            if isinstance(bg_feather_raw, dict): bg_feather_raw = '3'
            bg_feather = max(0, min(20, int(bg_feather_raw)))

            bg_edge_mode = parts.get('bg_edge_mode', 'on')
            if isinstance(bg_edge_mode, dict): bg_edge_mode = 'on'

            bg_spill = parts.get('bg_spill', 'on')
            if isinstance(bg_spill, dict): bg_spill = 'on'

            filename = Path(file_info['filename']).name
            ext = Path(filename).suffix.lower()
            if ext not in WATCH_EXTENSIONS:
                self._send_json({"error": f"Unsupported: {ext}"}, 400); return

            output_dir = BASE_DIR / ("output-1" if mode == 'anim' else "output-0")
            output_dir.mkdir(parents=True, exist_ok=True)

            config = dict(PROCESS_CONFIG); config["cell_size"] = cell_size
            config["threshold"] = bg_threshold
            config["edge_clean_depth"] = bg_feather if bg_edge_mode == 'on' else 0
            config["_spill"] = bg_spill == 'on'
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext, dir=str(BASE_DIR))
            try:
                tmp.write(file_info['data']); tmp.close()
                result = process_image(Path(tmp.name), output_dir, config, mode)
                Path(tmp.name).unlink(missing_ok=True)
                write_data_js()
                self._send_json({"ok": True, "message": "Done", "resultDir": str(result.relative_to(BASE_DIR)).replace("\\","/"), "mode": mode})
            except Exception as e:
                import traceback; traceback.print_exc()
                Path(tmp.name).unlink(missing_ok=True)
                self._send_json({"error": str(e)}, 500)
        except Exception as e:
            import traceback; traceback.print_exc()
            self._send_json({"error": str(e)}, 500)

    def _handle_video_upload(self):
        try:
            parts, err = self._read_multipart()
            if err: self._send_json({"error": err}, 400); return
            if 'file' not in parts or not isinstance(parts['file'], dict):
                self._send_json({"error": "No file"}, 400); return

            file_info = parts['file']
            fps = int(parts.get('fps', '8'))
            max_frames = int(parts.get('max_frames', '16'))
            cell_size_raw = parts.get('cell_size', '96')
            if isinstance(cell_size_raw, dict): cell_size_raw = '96'
            cell_size = max(16, min(1240, int(cell_size_raw)))

            bg_threshold_raw = parts.get('bg_threshold', '100')
            if isinstance(bg_threshold_raw, dict): bg_threshold_raw = '100'
            bg_threshold = max(10, min(300, int(bg_threshold_raw)))

            bg_feather_raw = parts.get('bg_feather', '3')
            if isinstance(bg_feather_raw, dict): bg_feather_raw = '3'
            bg_feather = max(0, min(20, int(bg_feather_raw)))

            bg_edge_mode = parts.get('bg_edge_mode', 'on')
            if isinstance(bg_edge_mode, dict): bg_edge_mode = 'on'

            bg_spill = parts.get('bg_spill', 'on')
            if isinstance(bg_spill, dict): bg_spill = 'on'

            filename = Path(file_info['filename']).name
            ext = Path(filename).suffix.lower()

            output_dir = BASE_DIR / "output-1"
            output_dir.mkdir(parents=True, exist_ok=True)

            config = dict(PROCESS_CONFIG); config["cell_size"] = cell_size
            config["threshold"] = bg_threshold
            config["edge_clean_depth"] = bg_feather if bg_edge_mode == 'on' else 0
            config["_spill"] = bg_spill == 'on'
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext, dir=str(BASE_DIR))
            try:
                tmp.write(file_info['data']); tmp.close()
                result = process_video(Path(tmp.name), output_dir, config, fps, max_frames)
                Path(tmp.name).unlink(missing_ok=True)
                write_data_js()
                self._send_json({"ok": True, "message": "Done", "resultDir": str(result.relative_to(BASE_DIR)).replace("\\","/"), "mode": "anim"})
            except Exception as e:
                import traceback; traceback.print_exc()
                Path(tmp.name).unlink(missing_ok=True)
                self._send_json({"error": str(e)}, 500)
        except Exception as e:
            import traceback; traceback.print_exc()
            self._send_json({"error": str(e)}, 500)

    def _handle_delete(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            rel_path = body.get("path", "")
            target = BASE_DIR / rel_path
            if not target.exists() or not target.is_dir():
                self._send_json({"error": "Not found"}, 404); return
            shutil.rmtree(target)
            write_data_js()
            self._send_json({"ok": True})
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _handle_delete_file(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            rel_path = body.get("path", "")
            target = BASE_DIR / rel_path
            if not target.exists() or not target.is_file():
                self._send_json({"error": "File not found"}, 404); return
            target.unlink()
            parent = target.parent
            if parent.exists() and not any(parent.iterdir()):
                parent.rmdir()
            self._send_json({"ok": True})
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _handle_rename(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            rel_path = body.get("path", "")
            new_name = body.get("newName", "").strip()
            if not new_name:
                self._send_json({"error": "Empty name"}, 400); return
            target = BASE_DIR / rel_path
            if not target.exists() or not target.is_dir():
                self._send_json({"error": "Not found"}, 404); return
            new_path = target.parent / new_name
            if new_path.exists():
                self._send_json({"error": "Name already exists"}, 409); return
            target.rename(new_path)
            write_data_js()
            self._send_json({"ok": True, "newPath": str(new_path.relative_to(BASE_DIR)).replace("\\","/")})
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _handle_save_grid(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            source = body.get("source", "")
            rows = int(body.get("rows", 4))
            cols = int(body.get("cols", 4))
            output_dir = body.get("output_dir", "output-0")
            raw_path = BASE_DIR / source
            if not raw_path.exists():
                self._send_json({"error": f"File not found: {source}"}, 404); return
            override = {
                "source": str(raw_path.as_posix()),
                "rows": rows,
                "cols": cols,
                "output_dir": str((BASE_DIR / output_dir).as_posix())
            }
            (BASE_DIR / "grid-override.json").write_text(json.dumps(override), encoding="utf-8")
            self._send_json({"ok": True, "message": f"Grid {rows}x{cols} submitted"})
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _handle_download(self, params):
        dir_path = params.get('dir', [None])[0]
        if not dir_path: self._send_json({"error": "missing dir"}, 400); return
        target = BASE_DIR / dir_path
        if not target.exists() or not target.is_dir(): self._send_404(); return
        try:
            buf = _io.BytesIO()
            with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
                all_files = sorted(target.rglob('*'))
                for f in all_files:
                    if f.is_file():
                        try:
                            zf.write(f, f.relative_to(target))
                        except Exception:
                            pass
                frames_dir = target / "frames"
                if frames_dir.exists():
                    frame_files = sorted(
                        [f for f in frames_dir.iterdir() if f.suffix == '.png'],
                        key=lambda x: _nat_key(x.name)
                    )
                    if frame_files:
                        try:
                            from PIL import Image as _PILImage
                            frames = [_PILImage.open(f).convert("RGBA") for f in frame_files]
                            gif_buf = _io.BytesIO()
                            save_transparent_gif(frames, gif_buf, 100)
                            zf.writestr("full-animation.gif", gif_buf.getvalue())
                        except Exception as eg:
                            print(f"[download] full-gif error: {eg}")
            data = buf.getvalue()
            name = target.name + '.zip'
            self.send_response(200)
            self.send_header('Content-Type', 'application/zip')
            self.send_header('Content-Disposition', f'attachment; filename="{name}"')
            self.send_header('Content-Length', str(len(data)))
            self._cors_headers()
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            import traceback; traceback.print_exc()
            self._send_json({"error": f"ZIP failed: {e}"}, 500)

    def _handle_full_gif(self, params):
        dir_path = params.get('dir', [None])[0]
        if not dir_path:
            self._send_json({"error": "missing dir"}, 400); return
        frames_dir = BASE_DIR / dir_path / "frames"
        if not frames_dir.exists():
            self._send_json({"error": "no frames directory"}, 404); return
        frame_files = sorted(
            [f for f in frames_dir.iterdir() if f.suffix == '.png'],
            key=lambda x: _nat_key(x.name)
        )
        if not frame_files:
            self._send_json({"error": "no frames found"}, 404); return
        try:
            frames = [Image.open(f).convert("RGBA") for f in frame_files]
            buf = _io.BytesIO()
            save_transparent_gif(frames, buf, 100)
            data = buf.getvalue()
            self.send_response(200)
            self.send_header('Content-Type', 'image/gif')
            self.send_header('Content-Length', str(len(data)))
            self._cors_headers()
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _handle_reprocess(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length)) if length else {}
        except Exception:
            body = {}
        dir_path = body.get('dir', '')
        if not dir_path:
            self._send_json({"error": "missing dir"}, 400); return
        entry = BASE_DIR / dir_path
        raw = entry / "raw.png"
        if not raw.exists():
            self._send_json({"error": "raw.png not found"}, 404); return
        try:
            cell_size = max(16, min(1240, int(body.get('cell_size', 96))))
            bg_threshold = max(10, min(300, int(body.get('bg_threshold', 100))))
            bg_feather = max(0, min(20, int(body.get('bg_feather', 3))))
            bg_edge_mode = body.get('bg_edge_mode', 'on')
            bg_spill = body.get('bg_spill', 'on')
            config = dict(PROCESS_CONFIG)
            config["cell_size"] = cell_size
            config["threshold"] = bg_threshold
            config["edge_clean_depth"] = bg_feather if bg_edge_mode == 'on' else 0
            config["_spill"] = bg_spill == 'on'
            raw_img = Image.open(raw).convert("RGBA")
            cleaned = remove_bg_magenta(raw_img.copy(), config["threshold"], config["edge_threshold"], config.get("_spill", True))
            cleaned.save(entry / "clean.png")
            meta = entry / "meta.json"
            grid_size = "4x4"
            if meta.exists():
                try:
                    m = json.loads(meta.read_text(encoding="utf-8"))
                    grid_size = m.get("grid", "4x4")
                except Exception: pass
            try:
                rows, cols = [int(x) for x in grid_size.lower().split("x")]
            except Exception:
                rows, cols = 4, 4
            frames, _frame_info = split_grid(raw_img, rows, cols, cell_size,
                config["threshold"], config["edge_threshold"],
                fit_scale=config["fit_scale"], trim_border_px=config["trim_border"],
                edge_clean_depth=config["edge_clean_depth"], align=config["align"],
                shared_scale=config["shared_scale"], component_mode=config["component_mode"],
                component_padding=config["component_padding"], min_component_area=config["min_component_area"],
                edge_touch_margin=config["edge_touch_margin"])
            if not frames:
                self._send_json({"error": "split failed"}); return
            sheet = compose_sheet(frames, rows, cols, cell_size)
            sheet.save(entry / "sheet.png")
            frames_dir = entry / "frames"
            if frames_dir.exists(): shutil.rmtree(frames_dir)
            frames_dir.mkdir(exist_ok=True)
            if rows == 4 and cols == 4:
                directions = ["down","left","right","up"]
                labels = [f"{d}-{i}" for d in directions for i in range(1, cols + 1)]
                for label, frame in zip(labels, frames):
                    frame.save(frames_dir / f"{label}.png")
            else:
                for i, frame in enumerate(frames):
                    frame.save(frames_dir / f"frame-{i+1}.png")
            strips_dir = entry / "strips"
            if strips_dir.exists(): shutil.rmtree(strips_dir)
            strips_dir.mkdir(exist_ok=True)
            gifs_dir = entry / "gifs"
            if gifs_dir.exists(): shutil.rmtree(gifs_dir)
            gifs_dir.mkdir(exist_ok=True)
            directions = ["down","left","right","up"]
            for row_idx, direction in enumerate(directions):
                row_frames = frames[row_idx * cols : (row_idx + 1) * cols]
                if row_frames:
                    compose_sheet(row_frames, 1, cols, cell_size).save(strips_dir / f"{direction}-strip.png")
                    save_transparent_gif(row_frames, gifs_dir / f"{direction}.gif", config["duration"])
            write_data_js()
            self._send_json({"ok": True, "frames": len(frames)})
        except Exception as e:
            import traceback; traceback.print_exc()
            self._send_json({"error": str(e)}, 500)

    def _handle_prompt_options(self):
        options = {
            "targets": {k: v for k, v in TARGET_MODES.items()},
            "npcRoles": {k: v for k, v in NPC_ROLES.items()},
            "frameLabels": {k: v for k, v in FRAME_LABELS.items()},
            "gridShapes": {k: v for k, v in GRID_SHAPES.items()},
        }
        self._send_json(options)

    def _handle_build_prompt(self, params):
        target = params.get('target', ['creature'])[0]
        mode = params.get('mode', ['idle'])[0]
        prompt = params.get('prompt', [''])[0]
        role = params.get('role', [''])[0]
        if not prompt:
            self._send_json({"error": "prompt required"}, 400); return
        try:
            prompt_text, seed = build_prompt(target, mode, prompt, role or None)
            self._send_json({"prompt": prompt_text, "seed": seed, "target": target, "mode": mode})
        except Exception as e:
            self._send_json({"error": str(e)}, 400)

    def log_message(self, format, *args): pass


class ThreadedHTTPServer(HTTPServer):
    allow_reuse_address = True
    def process_request(self, request, client_address):
        thread = threading.Thread(target=self._handle_request_thread, args=(request, client_address))
        thread.daemon = True; thread.start()
    def _handle_request_thread(self, request, client_address):
        try: self.finish_request(request, client_address)
        except Exception: self.handle_error(request, client_address)
        finally: self.shutdown_request(request)


def start_http_server(host='0.0.0.0', port=8765):
    server = ThreadedHTTPServer((host, port), SpriteForgeHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"   [WEB] http://localhost:{port}")
    return server


def start_watching(port=8765):
    dirs = [
        (BASE_DIR / "input-1", BASE_DIR / "output-1", BASE_DIR / "input-1/.processed"),
        (BASE_DIR / "input-0", BASE_DIR / "output-0", BASE_DIR / "input-0/.processed"),
    ]
    observers = []
    start_http_server(port=port)

    for inp, out, proc in dirs:
        inp.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
        p_mode = "anim" if inp.name == "input-1" else "static"
        process_existing(inp, out, proc, PROCESS_CONFIG, p_mode)
        write_data_js()

        class Handler(FileSystemEventHandler):
            def __init__(self, out_dir, proc_dir, mode):
                self.processing = set(); self.out_dir = out_dir; self.proc_dir = proc_dir; self.mode = mode
            def on_created(self, e):
                if e.is_directory: return
                fp = Path(e.src_path)
                if fp.suffix.lower() not in WATCH_EXTENSIONS or ".processed" in str(fp) or fp in self.processing: return
                self.processing.add(fp)
                try:
                    time.sleep(0.5)
                    if fp.suffix.lower() in VIDEO_EXTENSIONS:
                        process_video(fp, self.out_dir, PROCESS_CONFIG)
                    else:
                        process_image(fp, self.out_dir, PROCESS_CONFIG, self.mode)
                    self.proc_dir.mkdir(parents=True, exist_ok=True)
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    shutil.move(str(fp), str(self.proc_dir / f"{fp.stem}_{ts}{fp.suffix}"))
                    write_data_js()
                except Exception as e:
                    print(f"   [ERROR] {e}")
                    import traceback; traceback.print_exc()
                finally: self.processing.discard(fp)

        h = Handler(out, proc, p_mode)
        o = Observer()
        o.schedule(h, str(inp), recursive=False); o.start(); observers.append(o)

    class OutputHandler(FileSystemEventHandler):
        def on_any_event(self, e): write_data_js()
    for out_dir in [BASE_DIR / "output-1", BASE_DIR / "output-0"]:
        o = Observer()
        o.schedule(OutputHandler(), str(out_dir), recursive=True); o.start(); observers.append(o)

    print(f"\n{'='*50}")
    print(f"  Sprite Forge started!")
    print(f"  Open: http://localhost:{port}")
    print(f"{'='*50}\n")
    try:
        while True:
            time.sleep(1)
            check_grid_override()
    except KeyboardInterrupt:
        for o in observers: o.stop()
        for o in observers: o.join()
        print("\nStopped")


def main():
    parser = argparse.ArgumentParser(description="Sprite Forge")
    parser.add_argument("--once", action="store_true", help="Process existing files only")
    parser.add_argument("--port", type=int, default=8765, help="HTTP port")
    args = parser.parse_args()

    for inp, out, proc in [
        (BASE_DIR / "input-1", BASE_DIR / "output-1", BASE_DIR / "input-1/.processed"),
        (BASE_DIR / "input-0", BASE_DIR / "output-0", BASE_DIR / "input-0/.processed"),
    ]:
        inp.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
        p_mode = "anim" if inp.name == "input-1" else "static"
        process_existing(inp, out, proc, PROCESS_CONFIG, p_mode)
    write_data_js()

    if not args.once:
        start_watching(port=args.port)


if __name__ == "__main__":
    main()
