# All-In-One-Infer integration

Use `all-in-one-infer==3.1.0` with `model=harmonix-all` as the only learned music-analysis model.

## Facts exposed to the LLM director

Consume:

- BPM;
- beat timestamps;
- downbeat timestamps;
- beat positions in the bar;
- functional segments such as intro, verse, chorus, bridge, outro.

The LLM director decides which musical events become actual video cuts. Local code does not rank or select them.

## Device policy

The user chooses CPU, GPU, or Apple Silicon MPS before runtime setup.

- CPU is a supported first-class path but is slower.
- GPU on Windows/Linux uses a validated CUDA or ROCm/HIP PyTorch runtime.
- macOS CPU is first-class; Apple Silicon MPS is experimental and must be selected explicitly.
- Do not use Vulkan as a production backend for this pipeline.
- Do not silently switch to DirectML, Vulkan, MPS failure fallback, or CPU after GPU failure.

## Package and cache policy

`bootstrap` installs `torch`, `torchaudio`, and `all-in-one-infer==3.1.0` into a private venv. On macOS it uses the default PyPI wheels for CPU/MPS support; on Windows/Linux it may use the vendor-specific PyTorch indexes.

`all-in-one-infer` does not ship model checkpoints inside its PyPI wheel. The first `analyze` downloads the `harmonix-all`/Demucs weights into:

```text
<runtime-parent>/model-cache
<runtime-parent>/hf-cache
```

For air-gapped deployment, pre-populate those directories and set `MVC_OFFLINE_ROOT`/`MVC_OFFLINE_ONLY` when using a wheelhouse. Keep third-party licenses and notices with redistributed wheels and weights.

`music_profile.json` schema version 4 contains facts only; the legacy heuristic `cut_candidates` list is removed.

## macOS note

The upstream All-In-One/Demucs MPS operator coverage is narrower than CUDA/CPU. If MPS analysis fails, surface the original error and ask the user whether to switch to CPU. An alternative Apple Silicon-specific backend exists outside this skill, but it is not integrated here.
