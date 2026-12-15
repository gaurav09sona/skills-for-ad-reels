"""Create a local short-video research package with scripts and source screenshots."""

from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import json
import os
import re
import shutil
import time
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List
from urllib.parse import urlsplit

from .fast_script import generate_fast_scripts


FastScriptGenerator = Callable[[Dict[str, Any]], Awaitable[Dict[str, Any]]]


def _package_id(topic: str) -> str:
    digest = hashlib.sha256(topic.encode("utf-8")).hexdigest()[:10]
    return f"script_{int(time.time())}_{digest}"


def _safe_public_url(url: str) -> bool:
    try:
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return False
        hostname = parsed.hostname.lower().rstrip(".")
        if hostname in {"localhost", "localhost.localdomain"} or hostname.endswith(".local"):
            return False
        try:
            address = ipaddress.ip_address(hostname)
        except ValueError:
            return True
        return not (
            address.is_private
            or address.is_loopback
            or address.is_link_local
            or address.is_multicast
            or address.is_reserved
            or address.is_unspecified
        )
    except ValueError:
        return False


def _selected_script(result: Dict[str, Any]) -> Dict[str, Any] | None:
    scripts = result.get("scripts") or []
    if not scripts:
        return None
    for script in scripts:
        if script.get("version") == "故事叙事版":
            return script
    return scripts[0]


def select_visual_sources(
    result: Dict[str, Any],
    visual_count: int,
) -> List[Dict[str, Any]]:
    """Select diverse, script-relevant sources with authoritative pages first."""
    sources = [
        source
        for source in result.get("sources", [])
        if _safe_public_url(str(source.get("url") or ""))
    ]
    selected_script = _selected_script(result)
    supported = set((selected_script or {}).get("supporting_sources") or [])
    priority = {"official": 0, "major_media": 1, "web": 2}
    ordered = sorted(
        enumerate(sources),
        key=lambda item: (
            0 if item[1].get("id") in supported else 1,
            priority.get(str(item[1].get("source_type")), 3),
            item[0],
        ),
    )
    result_sources: List[Dict[str, Any]] = []
    seen_hosts = set()
    deferred: List[Dict[str, Any]] = []
    for _, source in ordered:
        hostname = urlsplit(str(source["url"])).netloc.lower()
        if hostname in seen_hosts:
            deferred.append(source)
            continue
        seen_hosts.add(hostname)
        result_sources.append(source)
        if len(result_sources) >= visual_count:
            return result_sources
    for source in deferred:
        result_sources.append(source)
        if len(result_sources) >= visual_count:
            break
    return result_sources


def build_visual_plan(
    result: Dict[str, Any],
    selected_sources: List[Dict[str, Any]],
    duration_seconds: int,
) -> List[Dict[str, Any]]:
    """Map selected source pages onto the middle of the selected script."""
    if not selected_sources:
        return []
    evidence_by_source: Dict[str, str] = {}
    for card in result.get("evidence_cards", []):
        for source_id in card.get("source_ids") or []:
            evidence_by_source.setdefault(str(source_id), str(card.get("claim") or ""))

    middle_start = min(13.0, duration_seconds * 0.18)
    middle_end = max(middle_start + 1, duration_seconds - min(16.0, duration_seconds * 0.2))
    slot = (middle_end - middle_start) / len(selected_sources)
    plan = []
    for index, source in enumerate(selected_sources, start=1):
        start = round(middle_start + slot * (index - 1), 2)
        end = round(middle_start + slot * index, 2)
        source_id = str(source.get("id") or f"S{index}")
        plan.append(
            {
                "id": f"V{index}",
                "source_id": source_id,
                "claim": evidence_by_source.get(source_id) or str(source.get("title") or ""),
                "source_title": str(source.get("title") or ""),
                "source_url": str(source.get("url") or ""),
                "source_type": str(source.get("source_type") or "web"),
                "start_seconds": start,
                "end_seconds": end,
                "recommended_crop": "保留来源名称、标题、日期和支持该主张的数据区域",
                "usage_note": "真实来源截图；发布前复核版权、事实口径和画面可读性",
            }
        )
    return plan


async def _capture_one(
    item: Dict[str, Any],
    screenshot_dir: Path,
    timeout_seconds: int,
    semaphore: asyncio.Semaphore,
) -> Dict[str, Any]:
    output_name = f"{item['id']}-{item['source_id']}.png"
    output_path = screenshot_dir / output_name
    playwright = os.getenv("PLAYWRIGHT_CLI") or shutil.which("playwright")
    result = dict(item)
    result.update(
        {
            "capture_status": "failed",
            "screenshot_path": None,
            "capture_error": None,
        }
    )
    if not playwright:
        result["capture_error"] = "Playwright CLI is not installed"
        return result

    command = [
        playwright,
        "screenshot",
        "--browser=chromium",
        "--viewport-size=1440,900",
        "--lang=zh-CN",
        "--color-scheme=light",
        "--wait-for-timeout=2500",
        f"--timeout={timeout_seconds * 1000}",
        result["source_url"],
        str(output_path),
    ]
    async with semaphore:
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout_seconds + 5,
            )
        except asyncio.TimeoutError:
            process.kill()
            await process.communicate()
            result["capture_error"] = f"Screenshot exceeded {timeout_seconds + 5} seconds"
            return result

    if process.returncode != 0:
        message = (stderr or stdout).decode("utf-8", errors="replace").strip()
        result["capture_error"] = re.sub(r"\s+", " ", message)[-500:]
        return result
    if not output_path.is_file() or output_path.stat().st_size < 5_000:
        result["capture_error"] = "Screenshot was empty or unexpectedly small"
        output_path.unlink(missing_ok=True)
        return result

    result["capture_status"] = "completed"
    result["screenshot_path"] = f"screenshots/{output_name}"
    return result


async def capture_visual_plan(
    plan: List[Dict[str, Any]],
    screenshot_dir: Path,
    timeout_seconds: int,
) -> List[Dict[str, Any]]:
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    semaphore = asyncio.Semaphore(3)
    return await asyncio.gather(
        *(
            _capture_one(item, screenshot_dir, timeout_seconds, semaphore)
            for item in plan
        )
    )


def _markdown_report(result: Dict[str, Any], visuals: List[Dict[str, Any]]) -> str:
    lines = [
        f"# {result.get('topic', '短视频研究报告')}",
        "",
        f"- 核验状态：{result.get('status', '')}",
        f"- 核验摘要：{result.get('verification_summary', '')}",
        "",
        "## 证据卡",
        "",
    ]
    for card in result.get("evidence_cards", []):
        source_ids = "、".join(card.get("source_ids") or [])
        lines.extend(
            [
                f"### {card.get('claim', '')}",
                "",
                str(card.get("evidence") or ""),
                "",
                f"- 置信度：{card.get('confidence', '')}",
                f"- 来源：{source_ids}",
                f"- 限制：{card.get('caveat', '')}",
                "",
            ]
        )
    lines.extend(["## 口播脚本", ""])
    for script in result.get("scripts", []):
        lines.extend(
            [
                f"### {script.get('version', '')}：{script.get('title', '')}",
                "",
                str(script.get("script") or ""),
                "",
            ]
        )
    lines.extend(["## 视觉素材", ""])
    for item in visuals:
        lines.append(
            f"- {item['id']} · {item['source_id']} · {item['capture_status']} · "
            f"{item['start_seconds']}-{item['end_seconds']}秒 · {item['source_title']}"
        )
    lines.extend(["", "## 来源", ""])
    for source in result.get("sources", []):
        lines.append(f"- {source.get('id')} [{source.get('title')}]({source.get('url')})")
    return "\n".join(lines).strip() + "\n"


async def generate_script_package(
    request_data: Dict[str, Any],
    *,
    generator: FastScriptGenerator = generate_fast_scripts,
    output_root: Path | None = None,
) -> Dict[str, Any]:
    started = time.monotonic()
    research = await generator(request_data)
    package_id = _package_id(str(request_data["topic"]))
    root = output_root or Path(os.getenv("SCRIPT_PACKAGE_OUTPUT_DIR", "outputs/script-packages"))
    package_dir = root / package_id
    package_dir.mkdir(parents=True, exist_ok=False)

    selected = (
        []
        if research.get("status") == "not_verified"
        else select_visual_sources(research, int(request_data.get("visual_count", 6)))
    )
    visual_plan = build_visual_plan(
        research,
        selected,
        int(request_data["duration_seconds"]),
    )
    if request_data.get("include_visuals", True):
        visual_plan = await capture_visual_plan(
            visual_plan,
            package_dir / "screenshots",
            int(request_data.get("screenshot_timeout_seconds", 20)),
        )
    else:
        visual_plan = [
            {
                **item,
                "capture_status": "skipped",
                "screenshot_path": None,
                "capture_error": None,
            }
            for item in visual_plan
        ]

    package_result = {
        **research,
        "package_id": package_id,
        "visual_assets": visual_plan,
    }
    (package_dir / "report.json").write_text(
        json.dumps(package_result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (package_dir / "sources.json").write_text(
        json.dumps(research.get("sources", []), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (package_dir / "visual-plan.json").write_text(
        json.dumps(visual_plan, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (package_dir / "report.md").write_text(
        _markdown_report(research, visual_plan),
        encoding="utf-8",
    )
    version_slugs = {
        "事实解释版": "fact",
        "反直觉版": "counterintuitive",
        "故事叙事版": "story",
    }
    for index, script in enumerate(research.get("scripts", []), start=1):
        version_name = str(script.get("version") or "")
        version = version_slugs.get(version_name) or re.sub(
            r"[^a-zA-Z0-9_-]+", "-", version_name
        ).strip("-")
        name = version or str(index)
        (package_dir / f"script-{index}-{name}.txt").write_text(
            str(script.get("script") or "").strip() + "\n",
            encoding="utf-8",
        )

    completed = sum(item["capture_status"] == "completed" for item in visual_plan)
    relative_dir = package_dir.as_posix()
    package_result.update(
        {
            "package_dir": relative_dir,
            "report_file": f"{relative_dir}/report.json",
            "markdown_file": f"{relative_dir}/report.md",
            "visual_plan_file": f"{relative_dir}/visual-plan.json",
            "package_metrics": {
                "screenshot_requested": len(visual_plan),
                "screenshot_completed": completed,
                "elapsed_seconds": round(time.monotonic() - started, 2),
            },
        }
    )
    return package_result
