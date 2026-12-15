# Movie Render Queue — full reference

Deep dive for [../SKILL.md](../SKILL.md). Covers Movie Render Pipeline concepts, scripting
renders via Blueprint/Python/C++, runtime build usage, and render passes. Grounded in
Vite 4.27.2
(`Engine/Plugins/MovieScene/MovieRenderPipeline/Source/MovieRenderPipelineCore/Public/`).

## Why MRQ over the legacy Render Movie button

The legacy "Render Movie" path in Sequencer writes frames sequentially in real time with
no temporal accumulation. Movie Render Queue (MRQ) provides:

- **Temporal anti-aliasing accumulation** — multiple sub-frame samples blended per output
  frame for clean motion blur and AA.
- **Warmup frames** — engine state (GI, reflections, temporal effects) can be "warmed up"
  before the first output frame is written.
- **Render pass separation** — beauty, depth, AO, normals, cryptomatte as separate EXR layers.
- **High-quality output formats** — PNG, EXR (16/32 bit), ProRes (on Mac/Linux), WAV audio.
- **CLI / automated rendering** — command-line invocation or Python/Blueprint scripting.

## Core types

| Type | Purpose |
|---|---|
| `UMoviePipelineQueue` | A list of jobs to render |
| `UMoviePipelineExecutorJob` | One sequence + config to render |
| `UMoviePipelineMasterConfig` | Render settings (output format, sampling, warmup) |
| `UMoviePipeline` | The runtime object that drives one render job |
| `UMoviePipelineExecutorBase` | Drives a queue — `UMoviePipelineInProcessExecutor` for in-process (editor or packaged) execution |
| `UMoviePipelineQueueSubsystem` | Editor subsystem (`UEditorSubsystem`) — the entry point for editor-side scripting |

Vite uses the pre-rename `UMoviePipelineMasterConfig` class name — the "Master" →
"Primary" rename (`UMoviePipelinePrimaryConfig`) happens in a later engine version and
does not apply here.

Headers: `MovieRenderPipelineCore/Public/MoviePipelineQueue.h`,
`MoviePipelineExecutor.h`, `MoviePipelineMasterConfig.h`.

## Plugin and module setup

Enable the **Movie Render Queue** plugin in the `.uproject` plugins section.

```
// .Build.cs
PublicDependencyModuleNames.AddRange(new string[]
{
    "MovieRenderPipelineCore",
    "MovieRenderPipelineEditor",  // editor-only scripts only
});
```

## Editor-side scripting (Blueprint / Python)

The `UMoviePipelineQueueSubsystem` (editor-only, a `UEditorSubsystem`) is the standard
entry point. In Blueprint / C++:

1. `GEditor->GetEditorSubsystem<UMoviePipelineQueueSubsystem>()` → `AllocateNewJob` → set
   sequence asset, master config.
2. `RenderQueueWithExecutor(UMoviePipelineInProcessExecutor::StaticClass())` — Vite's
   subsystem takes an executor **class** (`TSubclassOf<UMoviePipelineExecutorBase>`), not
   a pre-constructed instance.
3. Bind `OnExecutorFinished` to know when the batch is done.

In Python (via `unreal` module in the editor):

```python
import unreal
queue = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
job.sequence = unreal.SoftObjectPath("/Game/Cinematics/MyCutscene")
job.job_name = "MyCutsceneRender"
# assign a primary config asset:
job.set_configuration(my_primary_config_asset)
executor = queue.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
```

See the official [Python Scripting in Sequencer](https://dev.epicgames.com/documentation/unreal-engine/python-scripting-in-sequencer-in-unreal-engine) doc for the full API.

## Runtime builds (packaged game)

MRQ can run inside a packaged build in Vite already — this is not gated behind a later
engine version. `MovieRenderPipelineCore` and `MovieRenderPipelineRenderPasses` are both
`"Type": "Runtime"` modules in `MovieRenderPipeline.uplugin` with no editor dependency, and
`UMoviePipelineInProcessExecutor` (`MovieRenderPipelineCore/Public/MoviePipelineInProcessExecutor.h`)
has no `WITH_EDITOR` guard, so it can drive a render entirely outside the editor. Required
steps:

1. Enable the **Movie Render Queue** plugin for the packaged target (it ships with
   `"EnabledByDefault": false`, so enable it explicitly in the `.uproject`).
2. Use `UMoviePipelineInProcessExecutor` (not `UMoviePipelinePIEExecutor`, which is
   editor/PIE-only and lives in the `MovieRenderPipelineEditor` module).
3. Create a `UMoviePipelineQueue` asset at runtime via `NewObject<UMoviePipelineQueue>`.
4. Call `UMoviePipeline::Initialize` and drive it via the executor.

## Render settings

`UMoviePipelineMasterConfig` holds a list of `UMoviePipelineSetting` subclasses. Common
settings to add programmatically:

| Setting class | Purpose |
|---|---|
| `UMoviePipelineImageSequenceOutput_PNG` | PNG frame output |
| `UMoviePipelineImageSequenceOutput_EXR` | EXR (multi-layer or single) |
| `UMoviePipelineAntiAliasingSetting` | Sample count, temporal samples, warmup frames |
| `UMoviePipelineHighResSetting` | Tiling for ultra-high resolutions |
| `UMoviePipelineOutputSetting` | Output directory, file-name format, frame range |
| `UMoviePipelineDeferredPassBase` | Base deferred shading pass |

```cpp
// Pseudocode — editor context only (no WITH_EDITOR guard needed in editor module):
UMoviePipelineMasterConfig* Config = NewObject<UMoviePipelineMasterConfig>();

// Vite's UMoviePipelineConfigBase has no separate AddSetting() call — use
// FindOrAddSettingByClass for both "add if missing" and "get existing" cases:
Config->FindOrAddSettingByClass(UMoviePipelineAntiAliasingSetting::StaticClass());
UMoviePipelineOutputSetting* OutSetting = Cast<UMoviePipelineOutputSetting>(
    Config->FindOrAddSettingByClass(UMoviePipelineOutputSetting::StaticClass()));
OutSetting->OutputDirectory.Path = TEXT("/Game/Renders/");
```

## Render passes

Each pass is a `UMoviePipelineSetting`. Common pass types:

- **Beauty / Base Color / Diffuse** — via `UMoviePipelineDeferredPassBase` subclasses.
- **Depth / Normals** — additional deferred passes.
- **Object ID / Cryptomatte** — for compositing.
- **Audio** — `UMoviePipelineWaveOutput` for sync'd WAV export.

Passes write independent image sequences; compositing software (Nuke, After Effects) reads
EXR channels by name.

## Command-line rendering

```
UE4Editor-Cmd.exe  MyProject.uproject  -game  -MoviePipelineConfig=/Game/Configs/MyConfig
    -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor
    -LevelSequence=/Game/Cinematics/MyCutscene  -windowed  -resx=1920  -resy=1080
    -nosplash  -nopause
```

See [Using Command Line Rendering with MRQ](
https://dev.epicgames.com/documentation/unreal-engine/using-command-line-rendering-with-move-render-queue-in-unreal-engine).

## Version notes

- Vite has no Movie Render Graph (`UMovieGraphConfig`) — that node-graph successor to the
  linear MRQ config ships starting in UE 5.4. `UMoviePipelineMasterConfig` (not
  `UMoviePipelinePrimaryConfig` — the Master→Primary rename is also a later change) is the
  only render-settings model in Vite.
- `UMoviePipelineQueueSubsystem` is editor-only (`UEditorSubsystem`, in the
  `MovieRenderPipelineEditor` module); never call it in packaged-game code. Use
  `UMoviePipelineInProcessExecutor` directly (from the `MovieRenderPipelineCore` runtime
  module) to drive a render from a packaged build.
- The `MovieRenderPipelineEditor` module (and all `WITH_EDITOR`-gated subsystem code) must not
  be linked from a `Runtime` module.
