#!/usr/bin/env python3
"""
将视频动作 MP4 转成内嵌式 Lottie JSON 和预览页。

依赖：
  - ffmpeg：负责从 MP4 抽帧
  - Pillow：负责绿幕/蓝幕抠像、透明 WebP 输出

设计原则：
  - 动作列表来自 manifest，不写死在脚本里
  - 默认输出 512x512 / 24fps / WebP alpha q80 / base64 内嵌 JSON
  - 流程拆成两段：抽帧和抠像、透明帧封装和交付物生成
  - 注释尽量使用中文，方便后续维护
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError as exc:  # pragma: no cover - 环境缺依赖时给出清晰错误
    raise SystemExit("缺少 Pillow 或 NumPy。请先安装：pip install Pillow numpy") from exc


@dataclass
class Defaults:
    """manifest 顶层默认参数。"""

    schema_version: int = 1
    canvas: tuple[int, int] = (512, 512)
    timeline_fps: int = 24
    webp_quality: int = 80
    background_mode: str = "green-screen"
    default_max_size_mb: float = 7.0
    normalize_exposure: bool = True
    exposure_warmup_frames: int = 12
    exposure_min_gain: float = 0.84
    exposure_max_gain: float = 1.18
    fit_subject_to_canvas: bool = True
    subject_margin_px: int = 18
    subject_alpha_threshold: int = 16
    matting_endpoint: str = ""
    matting_token_env: str = ""
    matting_batch_size: int = 32
    matting_timeout_sec: int = 300
    matting_endpoint_type: str = "auto"
    matting_api_name: str = "matte_zip"
    review_matted: bool = False
    work_dir: Path | None = None
    single_action_preview: bool = True


@dataclass
class Action:
    """单个动作的转换配置。"""

    name: str
    output_name: str
    input_path: Path
    mode: str
    max_size_mb: float
    duration_sec: float | None
    background_mode: str
    normalize_exposure: bool
    exposure_warmup_frames: int
    exposure_min_gain: float
    exposure_max_gain: float
    fit_subject_to_canvas: bool
    subject_margin_px: int
    subject_alpha_threshold: int
    matting_endpoint: str
    matting_token_env: str
    matting_batch_size: int
    matting_timeout_sec: int
    matting_endpoint_type: str
    matting_api_name: str
    review_matted: bool
    work_dir: Path | None
    matted_dir: Path | None


@dataclass
class ConvertedFrames:
    """WebP output plus the source frame numbers used to build it."""

    webp_paths: list[Path]
    source_frame_numbers: list[int]
    missing_frame_numbers: list[int]
    deleted_frames_detected: bool


@dataclass
class MattedFrames:
    """抽帧和抠像阶段的透明 PNG 帧结果。"""

    images: list[Image.Image]
    source_frame_numbers: list[int]
    missing_frame_numbers: list[int]
    deleted_frames_detected: bool
    matted_dir: Path
    source_frame_count: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="视频动作 MP4 转内嵌 Lottie JSON")
    parser.add_argument("--manifest", required=True, help="动作 manifest JSON 路径")
    parser.add_argument("--output", help="输出目录；如果 manifest 写了 outputDir，可以省略")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg 可执行文件路径或命令名")
    parser.add_argument("--keep-work", action="store_true", help="保留中间帧，方便排查抠像问题")
    parser.add_argument("--matting-endpoint", help="覆盖 manifest 中的外部抠像 FastAPI/Gradio endpoint")
    parser.add_argument("--matting-token-env", help="覆盖 manifest 中读取 API token 的环境变量名")
    parser.add_argument("--matting-endpoint-type", choices=["auto", "fastapi", "gradio"], help="覆盖抠像 endpoint 类型")
    parser.add_argument("--matting-batch-size", type=int, help="覆盖每批上传帧数")
    parser.add_argument("--matting-timeout-sec", type=int, help="覆盖单批抠像请求超时秒数")
    parser.add_argument("--review-matted", action="store_true", help="云端抠像后打开 matted 文件夹并等待人工删帧确认")
    return parser.parse_args()


def resolve_optional_path(raw: Any, base_dir: Path) -> Path | None:
    """把 manifest 里的可选路径解析成绝对路径。"""

    if raw is None or str(raw).strip() == "":
        return None
    path = Path(str(raw))
    return path if path.is_absolute() else base_dir / path


def nested_get(data: dict[str, Any], section: str, key: str, fallback: Any = None) -> Any:
    """兼容 v1 平铺字段和 v2 分组字段。"""

    group = data.get(section)
    if isinstance(group, dict) and key in group:
        return group[key]
    return data.get(key, fallback)


def grouped_get(data: dict[str, Any], section: str, key: str, fallback: Any = None) -> Any:
    """只读取 v2 分组字段，避免和动作执行 mode 等同名字段冲突。"""

    group = data.get(section)
    if isinstance(group, dict) and key in group:
        return group[key]
    return fallback


def read_json_file(path: Path) -> dict[str, Any]:
    """Read a JSON file, accepting UTF-8 with or without BOM."""

    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_manifest(path: Path) -> tuple[Defaults, list[Action]]:
    """读取 manifest，并把相对路径解析到 manifest 所在目录。"""

    data = read_json_file(path)
    base_dir = path.parent

    canvas_raw = data.get("canvas", [512, 512])
    defaults = Defaults(
        schema_version=int(data.get("schemaVersion", 1)),
        canvas=(int(canvas_raw[0]), int(canvas_raw[1])),
        timeline_fps=int(data.get("timelineFps", 24)),
        webp_quality=int(data.get("webpQuality", 80)),
        background_mode=str(data.get("backgroundMode", nested_get(data, "matting", "mode", "green-screen"))),
        default_max_size_mb=float(data.get("defaultMaxSizeMB", 7)),
        normalize_exposure=bool(nested_get(data, "postprocess", "normalizeExposure", True)),
        exposure_warmup_frames=int(nested_get(data, "postprocess", "exposureWarmupFrames", 12)),
        exposure_min_gain=float(nested_get(data, "postprocess", "exposureMinGain", 0.84)),
        exposure_max_gain=float(nested_get(data, "postprocess", "exposureMaxGain", 1.18)),
        fit_subject_to_canvas=bool(nested_get(data, "postprocess", "fitSubjectToCanvas", True)),
        subject_margin_px=int(nested_get(data, "postprocess", "subjectMarginPx", 18)),
        subject_alpha_threshold=int(nested_get(data, "postprocess", "subjectAlphaThreshold", 16)),
        matting_endpoint=str(nested_get(data, "matting", "endpoint", data.get("mattingEndpoint", ""))).strip(),
        matting_token_env=str(nested_get(data, "matting", "tokenEnv", data.get("mattingTokenEnv", ""))).strip(),
        matting_batch_size=int(nested_get(data, "matting", "batchSize", data.get("mattingBatchSize", 32))),
        matting_timeout_sec=int(nested_get(data, "matting", "timeoutSec", data.get("mattingTimeoutSec", 300))),
        matting_endpoint_type=str(nested_get(data, "matting", "endpointType", data.get("mattingEndpointType", "auto"))).strip(),
        matting_api_name=str(nested_get(data, "matting", "apiName", data.get("mattingApiName", "matte_zip"))).strip(),
        review_matted=bool(nested_get(data, "matting", "reviewMatted", data.get("reviewMatted", False))),
        work_dir=resolve_optional_path(data.get("workDir"), base_dir),
        single_action_preview=bool(nested_get(data, "postprocess", "singleActionPreview", True)),
    )

    actions: list[Action] = []
    for item in data.get("actions", []):
        name = str(item["name"]).strip()
        if not name:
            raise ValueError("actions[].name 不能为空")
        output_name = str(item.get("outputName", name)).strip() or name
        mode = str(item.get("mode", "full")).strip().lower().replace("_", "-")

        input_path = resolve_optional_path(item.get("input", ""), base_dir) or base_dir

        actions.append(
            Action(
                name=name,
                output_name=output_name,
                input_path=input_path,
                mode=mode,
                max_size_mb=float(item.get("maxSizeMB", defaults.default_max_size_mb)),
                duration_sec=float(item["durationSec"]) if "durationSec" in item else None,
                background_mode=str(item.get("backgroundMode", grouped_get(item, "matting", "mode", defaults.background_mode))),
                normalize_exposure=bool(nested_get(item, "postprocess", "normalizeExposure", item.get("normalizeExposure", defaults.normalize_exposure))),
                exposure_warmup_frames=int(nested_get(item, "postprocess", "exposureWarmupFrames", item.get("exposureWarmupFrames", defaults.exposure_warmup_frames))),
                exposure_min_gain=float(nested_get(item, "postprocess", "exposureMinGain", item.get("exposureMinGain", defaults.exposure_min_gain))),
                exposure_max_gain=float(nested_get(item, "postprocess", "exposureMaxGain", item.get("exposureMaxGain", defaults.exposure_max_gain))),
                fit_subject_to_canvas=bool(nested_get(item, "postprocess", "fitSubjectToCanvas", item.get("fitSubjectToCanvas", defaults.fit_subject_to_canvas))),
                subject_margin_px=int(nested_get(item, "postprocess", "subjectMarginPx", item.get("subjectMarginPx", defaults.subject_margin_px))),
                subject_alpha_threshold=int(nested_get(item, "postprocess", "subjectAlphaThreshold", item.get("subjectAlphaThreshold", defaults.subject_alpha_threshold))),
                matting_endpoint=str(nested_get(item, "matting", "endpoint", item.get("mattingEndpoint", defaults.matting_endpoint))).strip(),
                matting_token_env=str(nested_get(item, "matting", "tokenEnv", item.get("mattingTokenEnv", defaults.matting_token_env))).strip(),
                matting_batch_size=int(nested_get(item, "matting", "batchSize", item.get("mattingBatchSize", defaults.matting_batch_size))),
                matting_timeout_sec=int(nested_get(item, "matting", "timeoutSec", item.get("mattingTimeoutSec", defaults.matting_timeout_sec))),
                matting_endpoint_type=str(nested_get(item, "matting", "endpointType", item.get("mattingEndpointType", defaults.matting_endpoint_type))).strip(),
                matting_api_name=str(nested_get(item, "matting", "apiName", item.get("mattingApiName", defaults.matting_api_name))).strip(),
                review_matted=bool(nested_get(item, "matting", "reviewMatted", item.get("reviewMatted", defaults.review_matted))),
                work_dir=resolve_optional_path(item.get("workDir"), base_dir) or defaults.work_dir,
                matted_dir=resolve_optional_path(item.get("mattedDir"), base_dir),
            )
        )

    if not actions:
        raise ValueError("manifest 中必须提供 actions")

    return defaults, actions


def run(cmd: list[str]) -> None:
    """运行外部命令，失败时保留原始命令方便定位。"""

    completed = subprocess.run(cmd, text=True)
    if completed.returncode != 0:
        raise RuntimeError(f"命令执行失败：{' '.join(cmd)}")


def extract_frames(ffmpeg: str, action: Action, defaults: Defaults, frame_dir: Path) -> None:
    """使用 ffmpeg 抽帧，并统一缩放/填充到目标画布。"""

    width, height = defaults.canvas
    vf = (
        f"fps={defaults.timeline_fps},"
        f"scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black"
    )

    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(action.input_path), "-vf", vf]
    if action.duration_sec:
        cmd.extend(["-t", str(action.duration_sec)])
    cmd.append(str(frame_dir / "frame_%05d.png"))
    run(cmd)


def key_color_for_mode(mode: str) -> tuple[int, int, int]:
    """根据背景模式选择目标抠像色。"""

    normalized = mode.lower().replace("_", "-")
    if normalized in {"green", "green-screen", "chroma-green"}:
        return (0, 255, 0)
    if normalized in {"blue", "blue-screen", "chroma-blue"}:
        return (0, 0, 255)
    raise ValueError(f"当前脚本只内置绿幕/蓝幕/直接抠像，不支持：{mode}")


def is_direct_matte_mode(mode: str) -> bool:
    """判断是否启用直接抠像模式。"""

    normalized = mode.lower().replace("_", "-")
    return normalized in {"direct", "direct-matting", "adaptive", "adaptive-screen"}


def is_external_matte_mode(mode: str) -> bool:
    """判断是否启用外部批量抠像服务。"""

    normalized = mode.lower().replace("_", "-")
    return normalized in {"external", "external-matting", "external-matting-batch", "birefnet", "birefnet-batch"}


def is_matte_only_mode(mode: str) -> bool:
    """判断是否只执行云端抠像并停在 matted 帧审核阶段。"""

    normalized = mode.lower().replace("_", "-")
    return normalized in {"matte-only", "matting-only", "external-matte-only", "external-matting-only"}


def chroma_key_image(image: Image.Image, key_rgb: tuple[int, int, int]) -> Image.Image:
    """
    简易绿幕/蓝幕抠像。

    这不是影视级 keyer，但适合纯色背景素材：
    - 与目标色越接近，alpha 越低
    - 与目标色距离足够大，alpha 保持不透明
    - 对边缘做过渡，减少硬边
    """

    rgba = image.convert("RGBA")
    arr = np.asarray(rgba, dtype=np.uint8).copy()
    rgb = arr[..., :3].astype(np.int32)
    key = np.asarray(key_rgb, dtype=np.int32)

    # 阈值沿用原实现，只把逐像素 Python 循环改成整帧矩阵计算。
    transparent_distance = 70
    opaque_distance = 165
    distance_span = opaque_distance - transparent_distance

    delta = rgb - key
    distance = np.sqrt(np.sum(delta * delta, axis=2))
    alpha = np.clip(
        ((distance - transparent_distance) / distance_span) * 255,
        0,
        255,
    ).astype(np.uint8)
    alpha[distance <= transparent_distance] = 0
    alpha[distance >= opaque_distance] = 255
    arr[..., 3] = alpha

    # 透明区域 RGB 归零，减少 WebP 编码时的脏色和体积。
    transparent = alpha == 0
    arr[transparent, 0:3] = 0

    # 简单去溢色：削弱与背景同色的通道，避免绿边/蓝边。
    visible = ~transparent
    if key_rgb == (0, 255, 0):
        neutral_green = np.maximum(arr[..., 0], arr[..., 2])
        spill = visible & (arr[..., 1] > neutral_green)
        arr[..., 1] = np.where(spill, neutral_green, arr[..., 1])
    elif key_rgb == (0, 0, 255):
        neutral_blue = np.maximum(arr[..., 0], arr[..., 1])
        spill = visible & (arr[..., 2] > neutral_blue)
        arr[..., 2] = np.where(spill, neutral_blue, arr[..., 2])

    return Image.fromarray(arr, mode="RGBA")


def direct_matte_image(image: Image.Image) -> Image.Image:
    """
    直接抠掉当前素材里的黄绿色渐变背景。

    这个模式不是标准绿幕色键，而是针对“背景不是纯绿、但明显偏黄绿/橄榄绿”的视频：
    - 从边缘估计背景颜色
    - 叠加黄绿色特征，避免误删白色宠物主体
    - 只删除从画面边缘连通进来的背景候选，减少主体内部误删
    - 对 mask 做轻微羽化，减少硬边
    """

    rgba = image.convert("RGBA")
    rgb_u8 = np.asarray(rgba, dtype=np.uint8)[..., :3]
    rgb = rgb_u8.astype(np.int16)
    r = rgb[..., 0]
    g = rgb[..., 1]
    b = rgb[..., 2]
    # 当前测试视频的背景是橄榄绿渐变；与白虎主体相比，它的 G 通道明显高于 R/B。
    # 采用严格规则，避免误删白色毛发、胸口阴影和眼睛。
    green_over_red = g - r
    green_over_blue = g - b
    candidate = (g > 105) & (green_over_red > 30) & (green_over_blue > 55)

    # 只保留与画布四边连通的背景候选，避免把主体内部的绿色反光误判为背景。
    background = edge_connected_mask(candidate)
    mask = Image.fromarray((background.astype(np.uint8) * 255), mode="L")
    mask = mask.filter(ImageFilter.GaussianBlur(0.8))

    arr = np.asarray(rgba, dtype=np.uint8).copy()
    alpha = 255 - np.asarray(mask, dtype=np.uint8)
    arr[..., 3] = alpha

    # 去掉主体边缘残留的绿色溢色，尤其是下巴、耳朵、脚边这类半透明边缘。
    visible = alpha > 0
    spill = visible & ((g - r) > 8) & ((g - b) > 18)
    neutral_green = np.maximum(arr[..., 0], arr[..., 2])
    arr[..., 1] = np.where(spill, neutral_green, arr[..., 1])

    # 完全透明区域 RGB 清零，避免编码后出现脏背景色。
    transparent = alpha < 8
    arr[transparent, 0:3] = 0
    arr[transparent, 3] = 0

    return Image.fromarray(arr, mode="RGBA")


def edge_connected_mask(candidate: np.ndarray) -> np.ndarray:
    """Return candidate pixels connected to the image border."""

    connected = np.zeros_like(candidate, dtype=bool)
    connected[0, :] = candidate[0, :]
    connected[-1, :] = candidate[-1, :]
    connected[:, 0] |= candidate[:, 0]
    connected[:, -1] |= candidate[:, -1]

    while True:
        neighbors = np.zeros_like(candidate, dtype=bool)
        neighbors[1:, :] |= connected[:-1, :]
        neighbors[:-1, :] |= connected[1:, :]
        neighbors[:, 1:] |= connected[:, :-1]
        neighbors[:, :-1] |= connected[:, 1:]

        grown = connected | (candidate & neighbors)
        if np.array_equal(grown, connected):
            return connected
        connected = grown


def image_luma_median(image: Image.Image) -> float:
    """Return a robust median luma for one RGB/RGBA frame."""

    rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    luma = rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722
    return float(np.median(luma))


def normalize_exposure_images(images: list[Image.Image], action: Action) -> list[Image.Image]:
    """Reduce Seedance warm-up exposure jumps in the first frames."""

    if not action.normalize_exposure or len(images) < 2:
        return images

    medians = np.asarray([image_luma_median(image) for image in images], dtype=np.float32)
    valid = medians[medians > 1]
    if len(valid) == 0:
        return images

    warmup_frames = max(0, min(action.exposure_warmup_frames, len(images)))
    reference_start = warmup_frames if warmup_frames < len(images) else 0
    reference = medians[reference_start:]
    reference = reference[reference > 1]
    if len(reference) == 0:
        reference = valid

    target = float(np.median(reference))
    min_gain = min(action.exposure_min_gain, action.exposure_max_gain)
    max_gain = max(action.exposure_min_gain, action.exposure_max_gain)

    normalized: list[Image.Image] = []
    for index, image in enumerate(images):
        if index >= warmup_frames or medians[index] <= 1:
            normalized.append(image)
            continue

        gain = float(np.clip(target / medians[index], min_gain, max_gain))
        if abs(gain - 1) < 0.01:
            normalized.append(image)
            continue

        rgba = image.convert("RGBA")
        arr = np.asarray(rgba, dtype=np.float32).copy()
        arr[..., :3] = np.clip(arr[..., :3] * gain, 0, 255)
        normalized.append(Image.fromarray(arr.astype(np.uint8), mode="RGBA"))

    return normalized


def alpha_bbox(image: Image.Image, alpha_threshold: int) -> tuple[int, int, int, int] | None:
    """Return the bounding box of visible alpha pixels."""

    alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
    ys, xs = np.where(alpha > alpha_threshold)
    if len(xs) == 0 or len(ys) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def union_alpha_bbox(images: list[Image.Image], alpha_threshold: int) -> tuple[int, int, int, int] | None:
    """Return one stable alpha bbox for the whole action to avoid frame jitter."""

    boxes = [alpha_bbox(image, alpha_threshold) for image in images]
    boxes = [box for box in boxes if box is not None]
    if not boxes:
        return None
    left = min(box[0] for box in boxes)
    top = min(box[1] for box in boxes)
    right = max(box[2] for box in boxes)
    bottom = max(box[3] for box in boxes)
    return left, top, right, bottom


def fit_subject_images_to_canvas(
    images: list[Image.Image],
    defaults: Defaults,
    action: Action,
) -> list[Image.Image]:
    """Scale the action-wide subject bbox close to the canvas edge."""

    if not action.fit_subject_to_canvas:
        return images

    bbox = union_alpha_bbox(images, action.subject_alpha_threshold)
    if bbox is None:
        return images

    width, height = defaults.canvas
    left, top, right, bottom = bbox
    subject_width = max(1, right - left)
    subject_height = max(1, bottom - top)
    margin = max(0, min(action.subject_margin_px, (min(width, height) // 2) - 1))
    target_width = max(1, width - margin * 2)
    target_height = max(1, height - margin * 2)
    scale = min(target_width / subject_width, target_height / subject_height)

    if abs(scale - 1) < 0.01:
        return images

    resampling = getattr(Image.Resampling, "LANCZOS", Image.LANCZOS)
    crop_box = (left, top, right, bottom)
    fitted: list[Image.Image] = []
    resized_width = max(1, int(round(subject_width * scale)))
    resized_height = max(1, int(round(subject_height * scale)))
    paste_x = (width - resized_width) // 2
    paste_y = (height - resized_height) // 2

    for image in images:
        cropped = image.crop(crop_box)
        resized = cropped.resize((resized_width, resized_height), resampling)
        canvas = Image.new("RGBA", defaults.canvas, (0, 0, 0, 0))
        canvas.alpha_composite(resized, (paste_x, paste_y))
        fitted.append(canvas)

    return fitted


def make_frame_zip(images: list[Image.Image], names: list[str]) -> bytes:
    """Pack normalized frames into a zip for the external matting service."""

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for image, name in zip(images, names):
            png = io.BytesIO()
            image.save(png, "PNG")
            archive.writestr(name, png.getvalue())
    return buffer.getvalue()


def post_matte_batch(endpoint: str, zip_bytes: bytes, token: str, timeout_sec: int) -> bytes:
    """POST one frame zip to a batch matting endpoint and return the response zip."""

    boundary = f"----video-to-lottie-{os.urandom(12).hex()}"
    body = io.BytesIO()
    body.write(f"--{boundary}\r\n".encode("ascii"))
    body.write(
        b'Content-Disposition: form-data; name="frames"; filename="frames.zip"\r\n'
        b"Content-Type: application/zip\r\n\r\n"
    )
    body.write(zip_bytes)
    body.write(f"\r\n--{boundary}--\r\n".encode("ascii"))

    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(endpoint, data=body.getvalue(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout_sec) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"external matting failed: HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"external matting failed: {exc}") from exc


def resolve_matting_endpoint_type(action: Action) -> str:
    """Return fastapi or gradio for the configured external matting endpoint."""

    endpoint_type = action.matting_endpoint_type.lower().replace("_", "-")
    if endpoint_type in {"fastapi", "gradio"}:
        return endpoint_type
    if endpoint_type != "auto":
        raise ValueError(f"unsupported mattingEndpointType: {action.matting_endpoint_type}")

    endpoint = action.matting_endpoint.rstrip("/")
    return "fastapi" if endpoint.endswith("/matte/batch") else "gradio"


def post_gradio_matte_batch(endpoint: str, zip_bytes: bytes, token: str, api_name: str) -> bytes:
    """Call a Gradio Space endpoint by API name and return the result zip bytes."""

    try:
        from gradio_client import Client, handle_file
    except ImportError as exc:
        raise RuntimeError(
            "Gradio matting endpoints require gradio_client. Install it with: pip install gradio_client"
        ) from exc

    api = api_name if api_name.startswith("/") else f"/{api_name}"
    with tempfile.TemporaryDirectory(prefix="seedance_gradio_matte_") as tmp:
        request_zip = Path(tmp) / "frames.zip"
        request_zip.write_bytes(zip_bytes)

        client = Client(endpoint.rstrip("/"))
        result = client.predict(handle_file(str(request_zip)), token, api_name=api)
        if isinstance(result, (list, tuple)):
            result = result[0]
        if not result:
            raise RuntimeError("Gradio matting endpoint returned an empty result")

        result_path = Path(str(result))
        if not result_path.exists():
            raise RuntimeError(f"Gradio matting result file not found: {result}")
        return result_path.read_bytes()


def post_external_matte_batch(action: Action, zip_bytes: bytes, token: str, timeout_sec: int) -> bytes:
    endpoint_type = resolve_matting_endpoint_type(action)
    if endpoint_type == "gradio":
        return post_gradio_matte_batch(action.matting_endpoint, zip_bytes, token, action.matting_api_name)
    return post_matte_batch(action.matting_endpoint, zip_bytes, token, timeout_sec)


def load_matted_zip(zip_bytes: bytes, expected_names: list[str], matte_dir: Path) -> list[Image.Image]:
    """Read same-name RGBA PNG frames from a matting response zip."""

    matte_dir.mkdir(parents=True, exist_ok=True)
    images: list[Image.Image] = []
    try:
        archive_context = zipfile.ZipFile(io.BytesIO(zip_bytes), "r")
    except zipfile.BadZipFile as exc:
        preview = zip_bytes[:500].decode("utf-8", errors="replace")
        raise RuntimeError(f"external matting response was not a zip: {preview}") from exc

    with archive_context as archive:
        members = {Path(name).name: name for name in archive.namelist() if not name.endswith("/")}
        missing = [name for name in expected_names if name not in members]
        if missing:
            raise RuntimeError(f"external matting response missing frames: {', '.join(missing[:5])}")

        for name in expected_names:
            with archive.open(members[name]) as item:
                image = Image.open(item).convert("RGBA")
                image.load()
            image.save(matte_dir / name)
            images.append(image)
    return images


def external_matte_images(
    source_images: list[Image.Image],
    frame_names: list[str],
    action: Action,
    matte_dir: Path,
) -> list[Image.Image]:
    """Run normalized frames through a configured external batch matting service."""

    endpoint = action.matting_endpoint
    if not endpoint:
        raise ValueError("external-matting-batch requires mattingEndpoint in manifest")

    batch_size = max(1, action.matting_batch_size)
    timeout_sec = max(1, action.matting_timeout_sec)
    token = os.environ.get(action.matting_token_env, "") if action.matting_token_env else ""
    matted_images: list[Image.Image] = []

    for start in range(0, len(source_images), batch_size):
        end = min(start + batch_size, len(source_images))
        batch_images = source_images[start:end]
        batch_names = frame_names[start:end]
        print(f"[external-matting] {action.name}: frames {start + 1}-{end}/{len(source_images)}")
        request_zip = make_frame_zip(batch_images, batch_names)
        response_zip = post_external_matte_batch(action, request_zip, token, timeout_sec)
        matted_images.extend(load_matted_zip(response_zip, batch_names, matte_dir))

    return matted_images


def external_matte_frames_only(
    frame_dir: Path,
    matted_dir: Path,
    action: Action,
) -> dict[str, Any]:
    """Send extracted frames to the external matting service and keep PNG results for review."""

    frame_paths = sorted(frame_dir.glob("frame_*.png"))
    if not frame_paths:
        raise RuntimeError(f"没有抽取到帧：{action.input_path}")

    frame_names = [frame_path.name for frame_path in frame_paths]
    source_images: list[Image.Image] = []
    for frame_path in frame_paths:
        with Image.open(frame_path) as source:
            source_images.append(source.convert("RGBA"))

    matted_dir.mkdir(parents=True, exist_ok=True)
    for old_frame in matted_dir.glob("*.png"):
        old_frame.unlink()

    external_matte_images(source_images, frame_names, action, matted_dir)
    matted_paths = sorted(matted_dir.glob("frame_*.png"))
    return {
        "mattedDir": str(matted_dir),
        "frames": len(matted_paths),
        "sourceFrames": len(frame_paths),
    }


def open_review_folder(path: Path) -> None:
    """Open the matted frame folder in the OS file browser for manual review."""

    try:
        if os.name == "nt":
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception as exc:  # pragma: no cover - UI convenience only
        print(f"[review] 无法自动打开文件夹，请手动打开：{path} ({exc})")


def load_matted_images_from_dir(matted_dir: Path, expected_count: int | None = None) -> tuple[list[Image.Image], list[int], list[int], bool]:
    """Load currently remaining reviewed PNG frames from a matted folder."""

    matted_paths = sorted(matted_dir.glob("frame_*.png"))
    if not matted_paths:
        matted_paths = sorted(matted_dir.glob("*.png"))
    if not matted_paths:
        raise RuntimeError(f"matted 文件夹里没有 PNG 帧：{matted_dir}")

    frame_pairs = [(frame_number_from_path(path), path) for path in matted_paths]
    frame_pairs.sort(key=lambda pair: (pair[0] is None, pair[0] or 0, pair[1].name))
    frame_numbers = [number for number, _path in frame_pairs if number is not None]
    missing_frame_numbers = detect_missing_frame_numbers(frame_numbers)

    images: list[Image.Image] = []
    for _number, path in frame_pairs:
        with Image.open(path) as image:
            loaded = image.convert("RGBA")
            loaded.load()
            images.append(loaded)

    deleted_frames_detected = bool(
        missing_frame_numbers
        or (frame_numbers and min(frame_numbers) > 1)
        or (expected_count is not None and len(images) < expected_count)
    )
    return images, frame_numbers, missing_frame_numbers, deleted_frames_detected


def review_matted_images(matted_dir: Path, expected_count: int) -> tuple[list[Image.Image], list[int], list[int], bool]:
    """Pause after external matting so a human can delete unstable frames."""

    print(f"[review] 云端抠像完成，已打开人工审核文件夹：{matted_dir}")
    print("[review] 请删除频闪/异常 PNG 帧；完成后回到此窗口按 Enter 继续封装。")
    open_review_folder(matted_dir)
    try:
        input()
    except EOFError:
        print("[review] 当前环境无法等待输入，直接使用现有 matted 帧继续。")
    return load_matted_images_from_dir(matted_dir, expected_count)


def extract_and_matte_action(frame_dir: Path, matted_dir: Path, defaults: Defaults, action: Action) -> MattedFrames:
    """第一阶段：读取抽出的 PNG 帧，完成曝光处理和抠像。"""

    external_matte = is_external_matte_mode(action.background_mode)
    key_rgb = None
    if not external_matte:
        key_rgb = None if is_direct_matte_mode(action.background_mode) else key_color_for_mode(action.background_mode)

    frame_paths = sorted(frame_dir.glob("frame_*.png"))
    frame_names = [frame_path.name for frame_path in frame_paths]
    source_images: list[Image.Image] = []
    for frame_path in frame_paths:
        with Image.open(frame_path) as source:
            source_images.append(source.convert("RGBA"))

    if not source_images:
        raise RuntimeError(f"没有抽取到帧：{action.input_path}")

    source_images = normalize_exposure_images(source_images, action)
    source_frame_numbers = list(range(1, len(source_images) + 1))
    missing_frame_numbers: list[int] = []
    deleted_frames_detected = False

    if external_matte:
        keyed_images = external_matte_images(source_images, frame_names, action, matted_dir)
        if action.review_matted:
            keyed_images, source_frame_numbers, missing_frame_numbers, deleted_frames_detected = review_matted_images(
                matted_dir,
                len(source_images),
            )
    else:
        keyed_images: list[Image.Image] = []
        for source in source_images:
            keyed = direct_matte_image(source) if key_rgb is None else chroma_key_image(source, key_rgb)
            keyed_images.append(keyed)
        matted_dir.mkdir(parents=True, exist_ok=True)
        for old_frame in matted_dir.glob("*.png"):
            old_frame.unlink()
        for index, image in enumerate(keyed_images, start=1):
            image.save(matted_dir / f"frame_{index:05d}.png")

    return MattedFrames(
        images=keyed_images,
        source_frame_numbers=source_frame_numbers,
        missing_frame_numbers=missing_frame_numbers,
        deleted_frames_detected=deleted_frames_detected,
        matted_dir=matted_dir,
        source_frame_count=len(source_images),
    )


def convert_matted_images_to_webp(
    matted: MattedFrames,
    webp_dir: Path,
    defaults: Defaults,
    action: Action,
) -> ConvertedFrames:
    """第二阶段前半：把透明 PNG 帧贴边并编码为透明 WebP。"""

    keyed_images = list(matted.images)
    keyed_images = fit_subject_images_to_canvas(keyed_images, defaults, action)

    webp_paths = write_webp_images(keyed_images, webp_dir, defaults, action)

    repair_first_frame_if_needed(webp_paths, defaults.webp_quality)
    return ConvertedFrames(
        webp_paths=webp_paths,
        source_frame_numbers=matted.source_frame_numbers,
        missing_frame_numbers=matted.missing_frame_numbers,
        deleted_frames_detected=matted.deleted_frames_detected,
    )


def write_webp_images(images: list[Image.Image], webp_dir: Path, defaults: Defaults, action: Action) -> list[Path]:
    """把连续动作帧写成透明 WebP。"""

    if webp_dir.exists():
        shutil.rmtree(webp_dir)
    webp_dir.mkdir(parents=True, exist_ok=True)

    webp_paths: list[Path] = []
    for index, image in enumerate(images, start=1):
        webp_path = webp_dir / f"{action.output_name}_{index:05d}.webp"
        # method=0 明显更快，适合批量测试；质量仍由 q80 控制。
        image.save(webp_path, "WEBP", quality=defaults.webp_quality, lossless=False, method=0)
        webp_paths.append(webp_path)
    return webp_paths


def repair_first_frame_if_needed(webp_paths: list[Path], webp_quality: int) -> None:
    """
    修复首帧误抠导致的循环闪烁。

    Seedance 视频有时第一帧会有局部色偏，颜色抠像容易把下巴/胸口误删。
    如果第一帧中下区域 alpha 明显低于第二帧，就用第二帧替换第一帧。
    """

    if len(webp_paths) < 2:
        return

    with Image.open(webp_paths[0]).convert("RGBA") as first, Image.open(webp_paths[1]).convert("RGBA") as second:
        width, height = first.size
        box = (
            int(width * 0.36),
            int(height * 0.46),
            int(width * 0.66),
            int(height * 0.70),
        )
        first_alpha = np.asarray(first.crop(box).getchannel("A"), dtype=np.float32).mean()
        second_alpha = np.asarray(second.crop(box).getchannel("A"), dtype=np.float32).mean()

        if second_alpha - first_alpha > 18:
            second.save(webp_paths[0], "WEBP", quality=webp_quality, lossless=False, method=0)


def make_lottie(action: Action, defaults: Defaults, webp_paths: list[Path]) -> dict[str, Any]:
    """生成逐帧图片式 Lottie JSON。"""

    width, height = defaults.canvas
    assets: list[dict[str, Any]] = []
    layers: list[dict[str, Any]] = []

    for index, webp_path in enumerate(webp_paths):
        asset_id = f"image_{index:05d}"
        encoded = base64.b64encode(webp_path.read_bytes()).decode("ascii")
        assets.append(
            {
                "id": asset_id,
                "w": width,
                "h": height,
                "u": "",
                "p": f"data:image/webp;base64,{encoded}",
                "e": 1,
            }
        )

        layers.append(
            {
                "ddd": 0,
                "ind": index + 1,
                "ty": 2,
                "nm": f"{action.output_name}_{index:05d}",
                "refId": asset_id,
                "sr": 1,
                "ks": {
                    "o": {"a": 0, "k": 100},
                    "r": {"a": 0, "k": 0},
                    "p": {"a": 0, "k": [width / 2, height / 2, 0]},
                    "a": {"a": 0, "k": [width / 2, height / 2, 0]},
                    "s": {"a": 0, "k": [100, 100, 100]},
                },
                "ao": 0,
                "ip": index,
                "op": index + 1,
                "st": index,
                "bm": 0,
            }
        )

    return {
        "v": "5.13.0",
        "fr": defaults.timeline_fps,
        "ip": 0,
        "op": len(webp_paths),
        "w": width,
        "h": height,
        "nm": action.output_name,
        "ddd": 0,
        "assets": assets,
        "layers": layers,
        "markers": [],
    }


def write_preview_file(output_dir: Path, items: list[dict[str, str]], preview_name: str) -> None:
    """生成本地预览页，用于验收透明背景和动作播放。

    预览页直接内嵌 JSON，避免 Chrome 打开 file:// 页面时拦截 fetch 本地 JSON。
    """

    buttons = "\n".join(
        f'<button data-name="{item["name"]}">{item["name"]}</button>' for item in items
    )
    first = items[0]["name"] if items else ""
    inline_data = {}
    for item in items:
        json_path = Path(item["jsonPath"])
        inline_data[item["name"]] = json.loads(json_path.read_text(encoding="utf-8"))

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Video to Lottie Preview</title>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.13.0/lottie.min.js"></script>
  <style>
    body {{ margin: 0; font-family: system-ui, sans-serif; background: #f3f4f6; color: #111827; }}
    main {{ max-width: 900px; margin: 32px auto; padding: 0 20px; }}
    .toolbar {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }}
    button {{ border: 1px solid #d1d5db; background: white; border-radius: 6px; padding: 8px 12px; cursor: pointer; }}
    button.active {{ border-color: #2563eb; color: #2563eb; }}
    .stage {{ width: 512px; height: 512px; max-width: 100%; background:
      linear-gradient(45deg, #d1d5db 25%, transparent 25%),
      linear-gradient(-45deg, #d1d5db 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #d1d5db 75%),
      linear-gradient(-45deg, transparent 75%, #d1d5db 75%);
      background-size: 32px 32px; background-position: 0 0, 0 16px, 16px -16px, -16px 0;
      border: 1px solid #d1d5db; }}
    #meta {{ margin-top: 12px; font-size: 14px; color: #4b5563; }}
  </style>
</head>
<body>
  <main>
    <div class="toolbar">{buttons}</div>
    <div id="stage" class="stage"></div>
    <div id="meta"></div>
  </main>
  <script>
    const stage = document.getElementById('stage');
    const meta = document.getElementById('meta');
    const animations = {json.dumps(inline_data, ensure_ascii=False, separators=(",", ":"))};
    let animation = null;

    function load(name) {{
      if (animation) animation.destroy();
      const data = animations[name];
      animation = lottie.loadAnimation({{
        container: stage,
        renderer: 'canvas',
        rendererSettings: {{ clearCanvas: true, progressiveLoad: false }},
        loop: true,
        autoplay: true,
        animationData: data
      }});
      meta.textContent = `${{name}}.json | ${{data.w}}x${{data.h}} | ${{data.fr}}fps | ${{data.op - data.ip}} frames`;
      document.querySelectorAll('button').forEach(btn => btn.classList.toggle('active', btn.dataset.name === name));
    }}

    document.querySelectorAll('button').forEach(btn => btn.addEventListener('click', () => load(btn.dataset.name)));
    if ({json.dumps(first)}) load({json.dumps(first)});
  </script>
</body>
</html>
"""
    (output_dir / preview_name).write_text(html, encoding="utf-8")


def write_previews(output_dir: Path, reports: list[dict[str, Any]], single_action_preview: bool) -> None:
    """生成唯一 demo 预览页。"""

    preview_items = [
        {
            "name": str(report["outputName"]),
            "jsonPath": str(report["output"]),
        }
        for report in reports
    ]
    if not preview_items:
        return

    write_preview_file(output_dir, preview_items, "preview.html")


def frame_number_from_path(path: Path) -> int | None:
    """从 frame_00040.png 这类文件名里提取原始帧号。"""

    digits = "".join(ch for ch in path.stem if ch.isdigit())
    return int(digits) if digits else None


def frame_range_text(frame_numbers: list[int]) -> str:
    """把帧号列表整理成简短范围文本。"""

    if not frame_numbers:
        return ""
    first = min(frame_numbers)
    last = max(frame_numbers)
    return str(first) if first == last else f"{first}-{last}"


def detect_missing_frame_numbers(frame_numbers: list[int]) -> list[int]:
    """检测 matted 中间帧号缺口，用来记录人工删帧痕迹。"""

    if not frame_numbers:
        return []
    existing = set(frame_numbers)
    return [number for number in range(min(frame_numbers), max(frame_numbers) + 1) if number not in existing]


def action_source_dir(action: Action) -> Path:
    """返回源素材同级目录，用作默认中间文件根目录。"""

    if action.input_path.exists() and action.input_path.is_dir():
        return action.input_path
    return action.input_path.parent


def default_work_dir_for_action(action: Action, output_dir: Path | None = None) -> Path:
    """默认把中间文件放在源文件同级的 _spl_work 目录。"""

    work_dir = action_source_dir(action) / "_spl_work"
    if output_dir and path_is_inside(work_dir, output_dir):
        return output_dir.parent / f"{output_dir.name}_spl_work"
    return work_dir


def path_is_inside(path: Path, root: Path) -> bool:
    """判断 path 是否位于 root 内，兼容旧 Python。"""

    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def action_work_root(output_dir: Path, action: Action) -> Path:
    """返回当前动作的中间文件根目录。"""

    if action.work_dir and not path_is_inside(action.work_dir, output_dir):
        preferred = action.work_dir / action.output_name
        legacy = action.work_dir / action.name
        return preferred if preferred.exists() or not legacy.exists() else legacy
    return default_work_dir_for_action(action, output_dir) / action.output_name


def report_dir_for_actions(defaults: Defaults, actions: list[Action], output_dir: Path) -> Path:
    """报告也属于过程文件，默认写到第一个源素材旁边。"""

    if defaults.work_dir and not path_is_inside(defaults.work_dir, output_dir):
        return defaults.work_dir
    if not actions:
        raise ValueError("没有动作，无法确定报告目录")
    return default_work_dir_for_action(actions[0], output_dir)


def write_first_frame_png(webp_paths: list[Path], output_dir: Path, action: Action) -> Path:
    """导出最终嵌入 JSON 的首帧为透明 PNG，便于交付验收。"""

    if not webp_paths:
        raise RuntimeError(f"{action.name} 没有可导出的首帧")
    first_frame_path = output_dir / f"{action.output_name}_first_frame.png"
    with Image.open(webp_paths[0]) as image:
        image.convert("RGBA").save(first_frame_path, "PNG")
    return first_frame_path


def clean_delivery_dir(output_dir: Path, keep_paths: list[Path]) -> None:
    """让交付目录只留下本次 demo、JSON 和首帧 PNG。"""

    keep = {path.resolve() for path in keep_paths}
    for child in output_dir.iterdir():
        resolved = child.resolve()
        if resolved in keep:
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def resolve_matted_dir(output_dir: Path, action: Action) -> Path:
    """定位 package-from-matted 模式要读取的 matted 文件夹。"""

    if action.matted_dir:
        return action.matted_dir

    root = action_work_root(output_dir, action)
    preferred = root / "matted"
    legacy = output_dir / "_workfiles" / action.name / "matted"
    if preferred.exists() or not legacy.exists():
        return preferred
    return legacy


def package_matted_frames_to_lottie(
    action: Action,
    defaults: Defaults,
    output_dir: Path,
    matted: MattedFrames,
    webp_dir: Path,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """第二阶段：把透明 PNG 帧封装成 WebP、Lottie、首帧和报告。"""

    converted = convert_matted_images_to_webp(matted, webp_dir, defaults, action)
    webp_paths = converted.webp_paths
    first_frame_path = write_first_frame_png(webp_paths, output_dir, action)

    lottie = make_lottie(action, defaults, webp_paths)
    json_path = output_dir / f"{action.output_name}.json"
    json_path.write_text(json.dumps(lottie, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    size_mb = json_path.stat().st_size / (1024 * 1024)
    report_extra = {
        "mattedSource": str(matted.matted_dir),
        "webpDir": str(webp_dir),
        "firstFramePng": str(first_frame_path),
        "sourceFrameRange": frame_range_text(converted.source_frame_numbers),
        "sourceFrameNumbers": converted.source_frame_numbers,
        "missingFrameNumbers": converted.missing_frame_numbers,
        "deletedFramesDetected": converted.deleted_frames_detected,
        "durationSec": round(len(webp_paths) / defaults.timeline_fps, 3) if defaults.timeline_fps else None,
        "packaged": True,
    }
    if extra:
        report_extra.update(extra)
    return build_action_report(
        action=action,
        defaults=defaults,
        output_path=json_path,
        frames=len(webp_paths),
        size_mb=size_mb,
        extra=report_extra,
    )


def package_from_matted(action: Action, defaults: Defaults, output_dir: Path) -> dict[str, Any]:
    """使用当前 matted 文件夹剩余帧重新封装，不补帧、不重新抠像。"""

    matted_dir = resolve_matted_dir(output_dir, action)
    if not matted_dir.exists():
        raise FileNotFoundError(f"找不到 matted 文件夹：{matted_dir}")

    matted_paths = sorted(matted_dir.glob("frame_*.png"))
    if not matted_paths:
        matted_paths = sorted(matted_dir.glob("*.png"))
    if not matted_paths:
        raise RuntimeError(f"matted 文件夹里没有 PNG 帧：{matted_dir}")

    frame_pairs = [(frame_number_from_path(path), path) for path in matted_paths]
    frame_pairs.sort(key=lambda pair: (pair[0] is None, pair[0] or 0, pair[1].name))
    frame_numbers = [number for number, _path in frame_pairs if number is not None]
    missing_frame_numbers = detect_missing_frame_numbers(frame_numbers)

    images: list[Image.Image] = []
    for _number, path in frame_pairs:
        with Image.open(path) as image:
            loaded = image.convert("RGBA")
            loaded.load()
            images.append(loaded)

    matted = MattedFrames(
        images=images,
        source_frame_numbers=frame_numbers,
        missing_frame_numbers=missing_frame_numbers,
        deleted_frames_detected=bool(missing_frame_numbers or (frame_numbers and min(frame_numbers) > 1)),
        matted_dir=matted_dir,
        source_frame_count=len(images),
    )
    webp_dir = action_work_root(output_dir, action) / "webp"
    return package_matted_frames_to_lottie(action, defaults, output_dir, matted, webp_dir)


def build_action_report(
    action: Action,
    defaults: Defaults,
    output_path: Path,
    frames: int,
    size_mb: float,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """统一生成 size-report/run-report 中的动作记录。"""

    report: dict[str, Any] = {
        "name": action.name,
        "outputName": action.output_name,
        "mode": action.mode,
        "input": str(action.input_path),
        "output": str(output_path),
        "frames": frames,
        "fps": defaults.timeline_fps,
        "canvas": list(defaults.canvas),
        "webpQuality": defaults.webp_quality,
        "backgroundMode": action.background_mode,
        "normalizeExposure": action.normalize_exposure,
        "exposureWarmupFrames": action.exposure_warmup_frames,
        "exposureMinGain": action.exposure_min_gain,
        "exposureMaxGain": action.exposure_max_gain,
        "fitSubjectToCanvas": action.fit_subject_to_canvas,
        "subjectMarginPx": action.subject_margin_px,
        "subjectAlphaThreshold": action.subject_alpha_threshold,
        "mattingEndpoint": action.matting_endpoint,
        "mattingEndpointType": action.matting_endpoint_type,
        "mattingApiName": action.matting_api_name,
        "mattingBatchSize": action.matting_batch_size,
        "mattingTimeoutSec": action.matting_timeout_sec,
        "sizeMB": round(size_mb, 3),
        "maxSizeMB": action.max_size_mb,
        "withinBudget": size_mb <= action.max_size_mb,
    }
    if extra:
        report.update(extra)
    return report


def apply_runtime_overrides(defaults: Defaults, actions: list[Action], args: argparse.Namespace) -> None:
    """Apply command-line overrides after manifest parsing.

    This keeps manifests portable while wrappers can bind them to the current
    matting server, token env var, and batching policy.
    """

    overrides: dict[str, Any] = {}
    if args.matting_endpoint:
        overrides["matting_endpoint"] = args.matting_endpoint.strip()
    if args.matting_token_env:
        overrides["matting_token_env"] = args.matting_token_env.strip()
    if args.matting_endpoint_type:
        overrides["matting_endpoint_type"] = args.matting_endpoint_type.strip()
    if args.matting_batch_size:
        overrides["matting_batch_size"] = max(1, int(args.matting_batch_size))
    if args.matting_timeout_sec:
        overrides["matting_timeout_sec"] = max(1, int(args.matting_timeout_sec))
    if args.review_matted:
        overrides["review_matted"] = True

    if not overrides:
        return

    for key, value in overrides.items():
        setattr(defaults, key, value)
    for action in actions:
        for key, value in overrides.items():
            setattr(action, key, value)


def convert_action(
    ffmpeg: str,
    action: Action,
    defaults: Defaults,
    output_dir: Path,
    keep_work: bool,
) -> dict[str, Any]:
    """转换单个动作，并返回体积报告。"""

    if action.mode in {"package-from-matted", "package", "repack-from-matted", "matted"}:
        return package_from_matted(action, defaults, output_dir)

    matte_only = is_matte_only_mode(action.mode)
    if action.mode not in {"full", "convert"} and not matte_only:
        raise ValueError(f"不支持的动作 mode：{action.mode}")

    if not action.input_path.exists():
        raise FileNotFoundError(f"找不到输入视频：{action.input_path}")

    if matte_only and not is_external_matte_mode(action.background_mode):
        raise ValueError("matte-only 模式需要把 backgroundMode 设置为 external/birefnet")

    work_root = Path(tempfile.mkdtemp(prefix=f"{action.name}_"))
    frame_dir = work_root / "frames"
    matted_dir = work_root / "matted"
    webp_dir = work_root / "webp"
    frame_dir.mkdir(parents=True)
    matted_dir.mkdir(parents=True)
    webp_dir.mkdir(parents=True)
    work_root_moved = False

    try:
        extract_frames(ffmpeg, action, defaults, frame_dir)
        matted = extract_and_matte_action(frame_dir, matted_dir, defaults, action)
        if matte_only:
            debug_dir = action_work_root(output_dir, action)
            if debug_dir.exists():
                shutil.rmtree(debug_dir)
            shutil.move(str(work_root), str(debug_dir))
            work_root_moved = True
            kept_matted_dir = debug_dir / "matted"
            return build_action_report(
                action=action,
                defaults=defaults,
                output_path=kept_matted_dir,
                frames=len(list(kept_matted_dir.glob("*.png"))),
                size_mb=0.0,
                extra={
                    "output": "",
                    "mattedDir": str(kept_matted_dir),
                    "sourceFrames": matted.source_frame_count,
                    "sourceFrameNumbers": matted.source_frame_numbers,
                    "missingFrameNumbers": matted.missing_frame_numbers,
                    "deletedFramesDetected": matted.deleted_frames_detected,
                    "readyForReview": True,
                    "packaged": False,
                },
            )

        return package_matted_frames_to_lottie(action, defaults, output_dir, matted, webp_dir)
    finally:
        if work_root_moved:
            pass
        elif keep_work:
            debug_dir = action_work_root(output_dir, action)
            if debug_dir.exists():
                shutil.rmtree(debug_dir)
            shutil.move(str(work_root), str(debug_dir))
        else:
            shutil.rmtree(work_root, ignore_errors=True)


def main() -> int:
    args = parse_args()
    manifest_path = Path(args.manifest).resolve()
    defaults, actions = load_manifest(manifest_path)
    apply_runtime_overrides(defaults, actions, args)

    manifest_data = read_json_file(manifest_path)
    manifest_output = resolve_optional_path(manifest_data.get("outputDir"), manifest_path.parent)
    if args.output:
        output_dir = Path(args.output).resolve()
    elif manifest_output:
        output_dir = manifest_output.resolve()
    else:
        raise ValueError("请通过 --output 或 manifest.outputDir 指定输出目录")
    output_dir.mkdir(parents=True, exist_ok=True)

    reports = []
    for action in actions:
        print(f"[转换] {action.name}: {action.input_path}")
        reports.append(convert_action(args.ffmpeg, action, defaults, output_dir, args.keep_work))

    if any(report.get("packaged", True) for report in reports):
        write_previews(output_dir, reports, defaults.single_action_preview)
        keep_paths = [output_dir / "preview.html"]
        for report in reports:
            if report.get("output"):
                keep_paths.append(Path(str(report["output"])))
            if report.get("firstFramePng"):
                keep_paths.append(Path(str(report["firstFramePng"])))
        clean_delivery_dir(output_dir, keep_paths)

    report_dir = report_dir_for_actions(defaults, actions, output_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / "size-report.json"
    report_path.write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
    run_report_path = report_dir / "run-report.json"
    run_report = {
        "schemaVersion": defaults.schema_version,
        "manifest": str(manifest_path),
        "outputDir": str(output_dir),
        "workDir": str(report_dir),
        "actions": reports,
    }
    run_report_path.write_text(json.dumps(run_report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[完成] 输出目录：{output_dir}")
    print(f"[完成] 体积报告：{report_path}")
    print(f"[完成] 运行报告：{run_report_path}")

    over_budget = [item for item in reports if not item["withinBudget"]]
    if over_budget:
        print("[提醒] 以下动作超过体积目标：", ", ".join(item["name"] for item in over_budget))
    return 0


if __name__ == "__main__":
    sys.exit(main())
