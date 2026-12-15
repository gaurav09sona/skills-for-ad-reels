# Local transcription with Whisper

Reuse a working local installation and cached model before installing or downloading anything. Keep speech processing local unless the user requests a remote service. Backend support and flags vary by version: inspect the installed runtime's help and consult its official documentation when selecting a new build.

## Discover the machine and select a backend

Inspect the OS, architecture, CPU cores/instruction support, available RAM, GPU and driver, then the installed Whisper runtime and model paths. Use available tools; missing diagnostic utilities alone do not justify installing a new stack.

- Linux: `lscpu`, `free -h`, `lspci -nn`, and `vulkaninfo --summary` for Vulkan; `nvidia-smi` for NVIDIA when present.
- macOS: `system_profiler SPHardwareDataType SPDisplaysDataType` and `sysctl -n hw.physicalcpu hw.memsize`.
- Windows PowerShell: `Get-CimInstance Win32_Processor`, `Get-CimInstance Win32_VideoController`, and `Get-CimInstance Win32_ComputerSystem`.
- Check `command -v whisper-cli` (PowerShell: `Get-Command whisper-cli`) and its help. Inspect existing project environments for Python runtimes only when relevant. Locate compatible cached models before downloading another copy.

| Available hardware/backend | Starting choice to validate |
| --- | --- |
| AMD or Intel GPU with working Vulkan | whisper.cpp built with Vulkan; verify the intended GPU is selected. On AMD, an existing supported ROCm/HIP build is also a candidate; verify exact GPU and runtime support before choosing it. |
| NVIDIA with working CUDA | Existing CUDA whisper.cpp or `faster-whisper` with CUDA; choose supported precision for the GPU and runtime. |
| Apple Silicon | whisper.cpp with Metal; reuse an existing working Core ML encoder setup when available. |
| CPU only, unsupported GPU, or GPU slower on the sample | CPU-optimized whisper.cpp or `faster-whisper` with CPU INT8. Use a build compatible with the CPU's instruction set. |

The presence of a GPU does not prove that the installed binary can use it. Do not select CUDA on AMD/Intel, or assume `faster-whisper` can use Vulkan/Metal. Verify the runtime's supported backends. A software Vulkan device such as lavapipe is CPU execution, not hardware GPU acceleration.

## Pedro's existing desktop installation

Known setup (recheck if moved or changed): AMD Ryzen 7 8745H, 8 physical cores / 16 threads, Radeon 780M integrated graphics, Linux with RADV Vulkan.

- Launcher: `~/.local/bin/whisper-cli` (normally available as `whisper-cli`). It is a shell wrapper that sets the bundled library path before executing the binary.
- Binary and shared libraries: `~/.local/share/whisper-vulkan/`.
- Model: `~/.local/share/whisper-vulkan/models/ggml-large-v3-turbo.bin` (multilingual).
- Prefer this Vulkan installation for transcription. Start with `-t 8`, keep GPU enabled, and inspect the logs for the Radeon device and actual Vulkan backend use. This thread count is a starting point, not a benchmarked optimum.
- Do not install `faster-whisper`, PyTorch, CUDA, or ROCm merely to satisfy an old Python import check. Do not redownload the existing model.

If a relocated archive fails with `libwhisper.so.1: cannot open shared object file`, check that the bundled libraries exist. A symlink alone does not add their directory to the dynamic loader's search path. Prefer the working wrapper; for a one-command fallback on this layout:

```bash
LD_LIBRARY_PATH="$HOME/.local/share/whisper-vulkan${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
  "$HOME/.local/share/whisper-vulkan/whisper-cli" --help
```

Use the same command-scoped environment for transcription if needed. Avoid changing global loader configuration. If the libraries themselves are missing, repair the installation rather than hiding the error with another backend.

## Transcribe into the project

Check the microphone channels first and extract the intended channel or mix. This example assumes that a mono mix is suitable. Run from the project folder, preserving the original source:

```bash
mkdir -p work transcripts
ffmpeg -nostdin -n -i "sources/take-01.mp4" -map 0:a:0 -vn \
  -ar 16000 -ac 1 -c:a pcm_s16le "work/take-01-whisper.wav"

# Set the actual spoken language (e.g. pt); use auto only when unknown.
# This command uses Pedro's installed model and PATH wrapper.
whisper-cli \
  -m "$HOME/.local/share/whisper-vulkan/models/ggml-large-v3-turbo.bin" \
  -f "work/take-01-whisper.wav" -l pt -t 8 \
  -otxt -osrt -ojf -of "transcripts/take-01"
```

Adapt the executable, compatible model path, thread count, and backend to other machines. `-of` is an output prefix without an extension; this invocation writes `.txt`, `.srt`, and full `.json` results. Use a new prefix for revised runs to preserve prior work. whisper.cpp GGML model files are not interchangeable with faster-whisper's CTranslate2 models.

Keep translation off unless requested (`-tr` translates to English). Use a multilingual model for non-English speech. Treat automatic text, segment boundaries, and token timing as draft data: review names, technical terms, silence hallucinations, and caption sync against the speech. Full JSON does not guarantee accurate word alignment; use supported alignment options when necessary and check their output.

For a sample or time-range extraction, record the source start offset. Timestamps in an extracted WAV are relative to that WAV: add the offset when mapping to source footage, and regenerate/remap captions against the final edit after cuts or speed changes.

## Validate and tune before the full shoot

1. Run a representative 15–30 second speech sample with the chosen model/language. Confirm that inference succeeds, the intended backend/device is actually used, and timestamped output matches the speech. `--help` alone does not test model loading or GPU inference.
2. Record runtime/model, device/backend, threads, precision or quantization, sample duration and elapsed time in the project's edit records. Reuse this setup on later runs unless hardware, runtime, or requirements change.
3. If speed is inadequate, compare a small number of reasonable configurations on the same sample. On CPU, start near the physical core count and adjust for contention; maximum logical threads are not automatically fastest. On an integrated GPU, compare GPU against CPU (`-ng` in whisper.cpp) if performance is unclear. Include model loading time when judging short jobs.
4. Balance speed, memory, and accuracy. Reuse large-v3-turbo here; consider a compatible quantized or smaller multilingual model when memory or turnaround requires it, then review accuracy. Avoid claiming a setup is the fastest without measurement.

When GPU access fails inside a sandbox, retry the diagnostic/inference with the environment's required permission before diagnosing a broken driver or switching to CPU. If acceleration remains unavailable, state the failure and use a suitable CPU fallback when feasible. Do not silently run a full shoot on CPU while reporting GPU acceleration.

Official references: [whisper.cpp backends, models and CLI](https://github.com/ggml-org/whisper.cpp), [faster-whisper hardware requirements and precision examples](https://github.com/SYSTRAN/faster-whisper).
