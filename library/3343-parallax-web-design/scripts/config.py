"""Optional project configuration (parallax.config.json). Stdlib-only.

The normal workflow never requires this file. When present, it supplies
defaults that explicit CLI options override:

    1. Explicit CLI options        (highest)
    2. parallax.config.json
    3. Built-in environment-safe defaults

Unknown keys and invalid values fail with actionable errors. Environment
variables cannot bypass network or checksum security controls.
"""

from __future__ import annotations

import json
from pathlib import Path

from profiles import DEFAULT_FORMAT, DEFAULT_QUALITY, POLISH_PROFILES

CONFIG_FILENAME = "parallax.config.json"

# key -> (validator, human description)
_VALIDATORS = {
    "polish": (lambda v: v in POLISH_PROFILES, f"one of {list(POLISH_PROFILES)}"),
    "rendering": (lambda v: v in ("auto", "canvas-sequence", "css-layers", "static"), "auto | canvas-sequence | css-layers | static"),
    "motion": (lambda v: v in ("auto", "full", "reduced"), "auto | full | reduced"),
    "profiles": (lambda v: isinstance(v, dict) and all(
        isinstance(p, dict) and isinstance(p.get("width"), int) and p["width"] > 0
        and (p.get("height") is None or (isinstance(p.get("height"), int) and p["height"] > 0))
        for p in v.values()), 'object of {"name": {"width": int, "height": int|null}}'),
    "maxOutputBytes": (lambda v: isinstance(v, int) and v > 0, "positive integer (bytes)"),
    "memoryBudgetMB": (lambda v: isinstance(v, dict) and all(
        isinstance(x, (int, float)) and x > 0 for x in v.values()), 'object like {"mobile": 96, "desktop": 192}'),
    "networkConcurrency": (lambda v: isinstance(v, int) and 1 <= v <= 16, "integer 1-16"),
    "preload": (lambda v: isinstance(v, dict) and all(
        k in ("ahead", "behind") and isinstance(x, int) and x >= 0 for k, x in v.items()), '{"ahead": int, "behind": int}'),
    "dprCap": (lambda v: isinstance(v, (int, float)) and 1 <= v <= 4, "number 1-4"),
    "format": (lambda v: v in ("webp", "avif", "jpg", "png"), "webp | avif | jpg | png"),
    "quality": (lambda v: isinstance(v, int) and 0 <= v <= 100, "integer 0-100"),
    "posterFrame": (lambda v: isinstance(v, int) and v >= 1, "integer >= 1 (1-based frame number)"),
    "contactSheet": (lambda v: isinstance(v, bool), "true | false"),
    "recon": (lambda v: isinstance(v, dict), "object (see README: timeoutMs, maxPages, maxDownloadBytes, allowPrivateNetwork, trace)"),
}

_RECON_KEYS = {"timeoutMs", "maxPages", "maxDownloadBytes", "allowPrivateNetwork", "trace", "scrollSteps", "waitAfterLoadMs"}


class ConfigError(SystemExit):
    pass


def load_config(explicit_path: Path | None) -> dict:
    """Load and validate the project config. Missing file -> empty config
    (unless explicitly requested, which is then an error)."""
    path = explicit_path or Path(CONFIG_FILENAME)
    if not path.exists():
        if explicit_path is not None:
            raise ConfigError(f"config file not found: {path}")
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"{path} is not valid JSON: {exc}")
    if not isinstance(data, dict):
        raise ConfigError(f"{path}: top level must be a JSON object")

    for key, value in data.items():
        if key not in _VALIDATORS:
            raise ConfigError(
                f"{path}: unknown key '{key}'. Valid keys: {', '.join(sorted(_VALIDATORS))}"
            )
        check, expected = _VALIDATORS[key]
        if not check(value):
            raise ConfigError(f"{path}: invalid value for '{key}' — expected {expected}, got {value!r}")

    recon = data.get("recon", {})
    for key in recon:
        if key not in _RECON_KEYS:
            raise ConfigError(
                f"{path}: unknown recon key '{key}'. Valid: {', '.join(sorted(_RECON_KEYS))}"
            )
    return data


def apply_config(args) -> dict:
    """Fill in argparse Namespace fields the CLI left unset. Returns the raw
    config dict for callers that need runtime-only keys."""
    cfg = load_config(getattr(args, "config", None))
    if getattr(args, "polish", None) is None and "polish" in cfg:
        args.polish = cfg["polish"]
    if getattr(args, "format", None) is None and "format" in cfg:
        args.format = cfg["format"]
    if getattr(args, "quality", None) is None and "quality" in cfg:
        args.quality = cfg["quality"]
    if getattr(args, "poster_frame", None) is None and "posterFrame" in cfg:
        args.poster_frame = cfg["posterFrame"]
    if getattr(args, "max_output_bytes", None) is None and "maxOutputBytes" in cfg:
        args.max_output_bytes = cfg["maxOutputBytes"]
    if not getattr(args, "contact_sheet", False) and cfg.get("contactSheet"):
        args.contact_sheet = True
    args.project_config = cfg
    return cfg


def runtime_options(cfg: dict) -> dict:
    """Subset of config that applies to the browser runtime (documented in
    references/parallax-pattern.md). Used when wiring templates."""
    out = {}
    for key in ("rendering", "motion", "memoryBudgetMB", "networkConcurrency", "preload", "dprCap"):
        if key in cfg:
            out[key] = cfg[key]
    return out
