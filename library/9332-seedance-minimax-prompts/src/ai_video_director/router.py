"""Route a VideoProjectSpec to the correct model-specific prompt compiler.

Compiler interface contract (each compilers module MUST implement exactly this):

    def compile(spec: dict, manifest: dict | None) -> dict:
        '''Compile a validated VideoProjectSpec into a generation request.

        Returns a dict conforming to schemas/generation-request.schema.json.
        Raises ai_video_director.validators.ValidationError with a clear,
        actionable message on any model constraint violation.
        '''

Compilers live in ``ai_video_director.compilers.seedance_25`` and
``ai_video_director.compilers.minimax_h3`` and are imported lazily, so this
package works (and is testable) before any compiler exists.

Capability isolation rule: the router never reads one model's capability data
to satisfy another model. Only ``max_duration_seconds`` defaults are mirrored
into AVAILABLE_MODELS for display; all enforcement happens in validators
against per-model data.
"""

from __future__ import annotations

import importlib
from collections.abc import Callable

from .validators import (
    ValidationError,
    load_model_constraints,
    validate_generation_request,
    validate_spec,
)

CompilerFn = Callable[[dict, "dict | None"], dict]

# Model id -> compilers submodule that provides compile().
_COMPILER_MODULES = {
    "seedance-2.5": "ai_video_director.compilers.seedance_25",
    "minimax-h3": "ai_video_director.compilers.minimax_h3",
}

_MODEL_DISPLAY = {
    "seedance-2.5": {
        "display_name": "Seedance 2.5 (ByteDance)",
        "surfaces": ["Dreamina", "Volcano Engine Ark"],
    },
    "minimax-h3": {
        "display_name": "MiniMax H3 (Hailuo)",
        "surfaces": ["MiniMax Hailuo", "MiniMax API"],
    },
}


def _build_available_models() -> dict[str, dict]:
    models: dict[str, dict] = {}
    for model_id, module_path in _COMPILER_MODULES.items():
        constraints = load_model_constraints(model_id)
        meta = _MODEL_DISPLAY[model_id]
        models[model_id] = {
            "id": model_id,
            "display_name": meta["display_name"],
            "max_duration_seconds": constraints["max_duration_seconds"],
            "surfaces": list(meta["surfaces"]),
            "compiler_module": module_path,
        }
    return models


# Public metadata about routable models. Duration values come from per-model
# capability data (or documented built-in defaults), never from the other model.
AVAILABLE_MODELS = _build_available_models()


class CompilerNotAvailableError(RuntimeError):
    """Raised when a model's compiler module has not been implemented yet."""


def get_compiler(model_id: str) -> CompilerFn:
    """Import and return the compile() function for one model.

    Raises ValidationError for unknown models and CompilerNotAvailableError
    when the compiler module is missing or does not expose compile().
    """
    if model_id not in _COMPILER_MODULES:
        known = ", ".join(sorted(_COMPILER_MODULES))
        raise ValidationError(f"Unknown model {model_id!r}. Known models: {known}.")
    module_path = _COMPILER_MODULES[model_id]
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError as exc:
        raise CompilerNotAvailableError(
            f"Compiler for {model_id} is not implemented yet "
            f"(expected module {module_path!r} exposing compile(spec, manifest))."
        ) from exc
    compile_fn = getattr(module, "compile", None)
    if not callable(compile_fn):
        raise CompilerNotAvailableError(
            f"Module {module_path!r} does not expose a callable compile(spec, manifest)."
        )
    return compile_fn


def route(
    spec: dict,
    manifest: dict | None = None,
    registry: dict[str, CompilerFn] | None = None,
) -> dict:
    """Validate a VideoProjectSpec and compile it with the right model compiler.

    Args:
        spec: VideoProjectSpec conforming to schemas/video-project.schema.json.
        manifest: Optional reference manifest passed through to the compiler.
        registry: Optional override mapping model id -> compile callable.
            Used by tests and embeddings; defaults to lazy module imports.

    Returns:
        A generation-request-shaped dict, re-validated against
        schemas/generation-request.schema.json before being returned.
    """
    validate_spec(spec)
    model_id = spec["model"]
    compile_fn = registry[model_id] if registry is not None else get_compiler(model_id)
    request = compile_fn(spec, manifest)
    if not isinstance(request, dict):
        raise ValidationError(
            f"Compiler for {model_id} returned {type(request).__name__}, expected a dict "
            f"conforming to generation-request.schema.json."
        )
    if request.get("model") != model_id:
        raise ValidationError(
            f"Compiler for {model_id} returned a request for model "
            f"{request.get('model')!r}; a compiler must only emit requests for its own model."
        )
    return validate_generation_request(request)
