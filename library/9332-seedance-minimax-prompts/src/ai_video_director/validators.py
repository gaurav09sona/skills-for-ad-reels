"""Schema and per-model constraint validation.

Hard rules enforced here:
- minimax-h3 duration must be within 4-15 seconds.
- seedance-2.5 duration must be within its model max (30s by default); longer
  timelines are only expressible through the official ``video-extension`` flow
  (at most two extensions, each its own generation within the cap).
- A generation request's ``mode`` must belong to the target model's own mode
  set. Capabilities never silently inherit across models.

Per-model constraints come from ``models/<model-id>/capability.yaml`` (owned by
the facts pipeline). When a capability file is absent, built-in defaults apply.
"""

from __future__ import annotations

import json
import warnings
from pathlib import Path

import jsonschema
import yaml

_REPO_ROOT = Path(__file__).resolve().parents[2]
_SCHEMAS_DIR = _REPO_ROOT / "schemas"
_MODELS_DIR = _REPO_ROOT / "models"

_MODEL_IDS = ("seedance-2.5", "minimax-h3")

# Built-in fallbacks used only when models/<id>/capability.yaml does not exist.
_DEFAULT_CONSTRAINTS: dict[str, dict] = {
    "seedance-2.5": {
        "max_duration_seconds": 30,
        "modes": ["text-to-video", "image-to-video", "video-extension", "video-edit"],
    },
    "minimax-h3": {
        "max_duration_seconds": 15,
        "min_duration_seconds": 4,
        "modes": [
            "text-to-video",
            "first-frame",
            "last-frame",
            "first-last-frame",
            "ref2va",
        ],
    },
}

_schema_cache: dict[str, dict] = {}


class ValidationError(ValueError):
    """Raised when a spec or generation request violates schema or model rules.

    Compilers must raise this error (with an actionable message) whenever a
    VideoProjectSpec asks for something the target model cannot do.
    """


def _load_schema(name: str) -> dict:
    """Load and cache a JSON schema from the repo's schemas/ directory."""
    if name not in _schema_cache:
        path = _SCHEMAS_DIR / name
        with path.open(encoding="utf-8") as fh:
            _schema_cache[name] = json.load(fh)
    return _schema_cache[name]


def load_model_constraints(model_id: str) -> dict:
    """Return the constraint set for one model.

    Reads ``models/<model_id>/capability.yaml`` when present and merges it over
    the built-in defaults. Constraint keys understood here:
    ``max_duration_seconds``, ``min_duration_seconds``, ``modes``.
    """
    if model_id not in _MODEL_IDS:
        raise ValidationError(
            f"Unknown model {model_id!r}. Known models: {', '.join(_MODEL_IDS)}."
        )
    constraints = dict(_DEFAULT_CONSTRAINTS[model_id])
    capability_path = _MODELS_DIR / model_id / "capability.yaml"
    if capability_path.is_file():
        try:
            with capability_path.open(encoding="utf-8") as fh:
                data = yaml.safe_load(fh) or {}
        except yaml.YAMLError as exc:
            warnings.warn(
                f"{capability_path} is not valid YAML ({exc}); using built-in defaults.",
                stacklevel=2,
            )
            return constraints
        if not isinstance(data, dict):
            warnings.warn(
                f"{capability_path} did not parse to a mapping; using defaults.",
                stacklevel=2,
            )
            return constraints
        for key in ("max_duration_seconds", "min_duration_seconds", "modes"):
            if key in data:
                constraints[key] = data[key]
    return constraints


def _validate_against_schema(instance: dict, schema_name: str, what: str) -> None:
    schema = _load_schema(schema_name)
    validator_cls = jsonschema.validators.validator_for(schema)
    validator_cls.check_schema(schema)
    validator = validator_cls(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.path))
    if errors:
        details = "; ".join(
            f"at /{'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}"
            for e in errors[:5]
        )
        raise ValidationError(f"{what} failed schema validation: {details}")


def _check_duration_constraints(model_id: str, duration: float, what: str) -> None:
    constraints = load_model_constraints(model_id)
    max_duration = constraints["max_duration_seconds"]
    min_duration = constraints.get("min_duration_seconds")
    if min_duration is not None and duration < min_duration:
        raise ValidationError(
            f"{what}: {model_id} duration must be at least {min_duration}s, "
            f"got {duration}s. Shorten the timeline or pick another model."
        )
    if duration > max_duration:
        raise ValidationError(
            f"{what}: {model_id} duration must be at most {max_duration}s, "
            f"got {duration}s. This is a hard model limit; split the video or "
            f"use the model's official extension flow instead of exceeding it."
        )


def _check_mode_constraints(model_id: str, mode: str, what: str) -> None:
    constraints = load_model_constraints(model_id)
    allowed = constraints["modes"]
    if mode not in allowed:
        raise ValidationError(
            f"{what}: mode {mode!r} is not an official {model_id} mode "
            f"(allowed: {', '.join(allowed)}). Modes are per-model and never "
            f"inherited from another model."
        )


def validate_spec(spec: dict) -> dict:
    """Validate a VideoProjectSpec against its schema and model constraints.

    Returns the spec unchanged on success; raises ValidationError otherwise.
    """
    if not isinstance(spec, dict):
        raise ValidationError(f"VideoProjectSpec must be a mapping, got {type(spec).__name__}.")
    _validate_against_schema(spec, "video-project.schema.json", "VideoProjectSpec")
    _check_duration_constraints(spec["model"], spec["duration_seconds"], "VideoProjectSpec")
    mode = spec.get("mode")
    if mode is not None:
        _check_mode_constraints(spec["model"], mode, "VideoProjectSpec")
    return spec


def validate_generation_request(request: dict) -> dict:
    """Validate a compiler-produced generation request.

    Checks the schema, the per-model duration limits, and that the request's
    mode is an official mode of the request's own model.
    """
    if not isinstance(request, dict):
        raise ValidationError(
            f"GenerationRequest must be a mapping, got {type(request).__name__}."
        )
    _validate_against_schema(request, "generation-request.schema.json", "GenerationRequest")
    _check_duration_constraints(
        request["model"], request["duration_seconds"], "GenerationRequest"
    )
    _check_mode_constraints(request["model"], request["mode"], "GenerationRequest")
    return request


def validate_example(example_path: str | Path) -> dict:
    """Load an example file and validate it as a VideoProjectSpec.

    Accepts JSON or YAML examples. Raises ValidationError with the file path
    included in the message when the example is invalid.
    """
    path = Path(example_path)
    if not path.is_file():
        raise ValidationError(f"Example file not found: {path}")
    text = path.read_text(encoding="utf-8")
    try:
        if path.suffix.lower() == ".json":
            data = json.loads(text)
        else:
            data = yaml.safe_load(text)
    except (json.JSONDecodeError, yaml.YAMLError) as exc:
        raise ValidationError(f"Example {path} is not parseable: {exc}") from exc
    try:
        return validate_spec(data)
    except ValidationError as exc:
        raise ValidationError(f"Example {path} is invalid: {exc}") from exc
