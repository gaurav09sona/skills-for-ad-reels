---
name: blender-headless-batch-render-pipeline
description: Audit headless Blender Python (blender -b --python) batch render pipelines for exact Blender version pinning, --factory-startup clean addon isolation, --python-exit-code 1 error propagation, Cycles/EEVEE backend and GPU device selection, AgX/ACES/Standard color-management locking across OpenEXR and PNG/MP4 outputs, and post-render contiguous frame-gap verification. Use when reviewing render-farm scripts, headless CLI invocations, or color-pipeline mismatches. Not for interactive modeling/sculpting, asset look-dev, or claiming render passes without executed output logs.
metadata:
  tier: open
  level: L3
  domain: asset-3d-vfx
  install: optional
  keywords: [blender, headless render, factory-startup, cycles, eevee, agx, aces, openexr, batch pipeline, frame gap]
  output-license: the user's own scene and assets; the skill adds no third-party content
  verified-runtimes: [codex-cli]
---

# Blender Headless Batch Render Pipeline

Headless Blender farm jobs fail quietly when unpinned binaries shift `BLENDER_EEVEE_NEXT` or `AgX` defaults, user preferences leak stale addons, Python exceptions exit `0`, or intermediate 8-bit PNGs bake the wrong view transform. Audit invocation flags, device selection, color management, and frame-range integrity, and mark any unexecuted render or encode run as `NOT VERIFIED`.

## 1. CLI determinism, version pinning, and exit codes

Check the exact command line and Blender bootstrap before touching scene data:

- **Exact version pin**:
  - Ban unpinned `blender` on `PATH`. Require an explicit binary path or locked version assertion (`bpy.app.version >= ...` / exact `(major, minor, patch)` check) so Blender 3.x vs 4.x (`BLENDER_EEVEE` vs `BLENDER_EEVEE_NEXT`, `Filmic` vs `AgX` default) cannot drift across farm nodes.
- **Clean startup state**:
  - Require `-b` (`--background`) and `--factory-startup` so local `userpref.blend` addons, custom keymaps, or OCIO overrides never alter farm renders. Enable only explicitly required built-in/project addons inside the Python script.
- **Strict error propagation**:
  - Require `--python-exit-code 1` (and `set -euo pipefail` in wrapper shells) so any unhandled Python exception inside `--python` fails the job non-zero instead of returning `exit 0`.
  - Pass script arguments after `--` and parse via `sys.argv[sys.argv.index("--") + 1:]` so Blender CLI flags never collide with pipeline flags.

## 2. Engine backend and compute device selection

Verify explicit engine and hardware configuration inside the Python script rather than relying on saved `.blend` defaults:

- **Render engine**:
  - Set `scene.render.engine` explicitly (`'CYCLES'`, `'BLENDER_EEVEE_NEXT'` on 4.2+, or `'BLENDER_EEVEE'`), plus deterministic sample/denoise/resolution settings (`samples`, `use_denoising`, `resolution_x`, `resolution_y`, `resolution_percentage = 100`).
- **Cycles device selection**:
  - When using Cycles GPU (`scene.cycles.device = 'GPU'`), configure `prefs = bpy.context.preferences.addons['cycles'].preferences`, set `prefs.compute_device_type` (`'OPTIX'`, `'CUDA'`, `'HIP'`, `'METAL'`, or `'ONEAPI'`), **always call `prefs.get_devices()` explicitly** (even alongside `refresh_devices()`, and flag scripts missing `prefs.get_devices()` or `compute_device_type` as `FAIL`), and enable non-CPU GPU devices while logging or failing if only CPU exists so nodes do not silently crawl on CPU.

## 3. Color management lock (`AgX` / `ACES` / `Standard`) and OpenEXR vs PNG/MP4

Lock color settings before `bpy.ops.render.render(animation=True)` or output encoding:

- **View transform lock**:
  - Explicitly set `scene.display_settings.display_device = 'sRGB'`, `scene.view_settings.view_transform` (`'AgX'`, `'ACES'` via custom OCIO, `'Filmic'`, or `'Standard'`), `scene.view_settings.look` (for example `'AgX - Medium High Contrast'` or `'None'`), `scene.view_settings.exposure`, and `scene.view_settings.gamma = 1.0`.
- **Linear EXR intermediate vs display-referred PNG/MP4**:
  - For compositing, grading, or clean `AgX` MP4 mastering, render frames to **linear scene-referred `OPEN_EXR`** (`image_settings.file_format = 'OPEN_EXR'`, `color_mode = 'RGBA'` or `'RGB'`, `color_depth = '16'` half-float or `'32'` full-float, `exr_codec = 'ZIP'` or `'DWAA'`). OpenEXR stores raw scene-referred linear values without baking `view_transform`.
  - Flag pipelines that write **8-bit `PNG`** (`color_depth = '8'`) as intermediates under default `view_transform`: 8-bit PNG bakes the display transform and clips HDR highlights, preventing downstream grading or accurate `AgX` tone-mapping.
  - When encoding `MP4` (via Blender VSE or `ffmpeg` / `ocio`), apply the target `AgX` / `ACES` view transform exactly once during the EXR-to-display encode step (avoid double-applying `AgX` or `sRGB` curves).

## 4. Frame-range and missing-frame verification

Never treat `exit 0` from `blender -b` as proof that all frames exist and are readable:

- **Contiguous `frame_start..frame_end` scan**:
  - After rendering, verify every expected frame `f` in `range(frame_start, frame_end + 1, frame_step)` exists on disk, has file size `> 0` (and above a minimum byte floor / valid magic header, e.g. `0x76 0x2f 0x31 0x01` for OpenEXR), and matches expected frame count `(frame_end - frame_start) // frame_step + 1`.
  - Check `scene.render.use_overwrite` / `use_placeholder` behavior when resuming partial jobs so zero-byte lock placeholders are not mistaken for finished frames.

## 5. Output contract

Deliver four sections in order:

1. **CLI and backend determinism table**:
   `| Check | Current Behavior | Risk / Failure Mode | Required Fix | Verdict |`
   Cover Blender version pin, `--factory-startup`, `--python-exit-code 1`, engine/device setup, and frame-range handling.
2. **Color management and output encoding table**:
   `| Stage | Format / Depth | View Transform / Space | Issue | Required Setting | Verdict |`
3. **Concrete Python + CLI + post-render gap-check fixes**: ready-to-use snippets for `blender` CLI flags, Cycles device/AgX lock, OpenEXR output, and contiguous frame-gap verification.
4. **Verification status (`NOT VERIFIED`)**: mark actual headless render execution, GPU device availability, EXR/MP4 color output inspection, and frame-gap test runs as `NOT VERIFIED` whenever actual render logs or frame outputs were not provided.
