# WSL Headless WebGL — Vision Loop Setup

Session date: 2026-06-02

## Goal

Run the vision feedback loop on WSL: headless Chromium captures a screenshot of a WebGL (Three.js/R3F) page, vision model critiques it.

## What was verified working

```
$ LIBGL_ALWAYS_SOFTWARE=1 xvfb-run glxinfo | grep "OpenGL renderer"
OpenGL renderer string: llvmpipe (LLVM 21.1.8, 256 bits)
OpenGL version string: 4.5 (Compatibility Profile) Mesa 26.0.3-1ubuntu1
```

Mesa llvmpipe software renderer provides full OpenGL 4.5. Mesa packages installed:

```bash
sudo apt-get install -y mesa-utils libegl-mesa0 libegl1-mesa-dev \
  libgl1-mesa-dri mesa-vulkan-drivers libglx-mesa0 mesa-libgallium vulkan-tools xvfb
```

## What does NOT work

**Snap chromium cannot initialize headless WebGL**, even with Mesa available. Every flag combination produces the same 13,929-byte blank screenshot (CSS renders, canvas is empty):

| Flag combination | Result |
|-----------------|--------|
| `--use-gl=swiftshader --enable-unsafe-swiftshader` | Blank (13,929 bytes) |
| `--use-gl=egl` + `LIBGL_ALWAYS_SOFTWARE=1` | Blank (13,929 bytes) |
| `--use-gl=angle --use-angle=swiftshader` | Blank (13,929 bytes) |
| `LD_LIBRARY_PATH` pointing to Mesa DRI | Blank (13,929 bytes) |
| Playwright with its own Chromium | Blank (9,891 bytes) |
| Puppeteer | Can't install (no Ubuntu 26.04 binary) |

Root cause: snap confinement prevents chromium from accessing host Mesa libraries regardless of `LD_LIBRARY_PATH` or environment variables. ANGLE/SwiftShader initialization fails with `xcb_connect() failed, error 1` even with xvfb providing a display.

## What SHOULD work (not yet tested)

### Option A: Google Chrome .deb (non-snap)
```bash
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb

# Then:
xvfb-run -a -s "-screen 0 1920x1080x24" \
  google-chrome-stable --headless=new --no-sandbox \
  --enable-webgl --ignore-gpu-blocklist \
  --screenshot=output.png --window-size=1920,1080 \
  http://localhost:5173
```
Download was timing out during this session — retry on faster network.

### Option B: WSLg (Windows 11 only)
```powershell
# In PowerShell (Admin):
wsl --update
wsl --shutdown
```
After WSLg is active, GUI apps get real GPU + display. Chromium should use hardware WebGL.

### Option C: Windows-side browser
`http://localhost:5173` is reachable from Windows Chrome/Edge. Use for manual visual testing while the vision loop is blocked.

## Fallback: Capture canvas directly

If screenshots work but WebGL doesn't, try extracting the canvas via `toDataURL()`:

```javascript
// In browser context
const canvas = document.querySelector('canvas');
const dataUrl = canvas.toDataURL('image/png');
// dataUrl contains the WebGL render output
```

This works regardless of whether the screenshot engine can composite WebGL layers.

## Key insight

Snap packages on WSL are not suitable for headless WebGL testing. Use apt-installed browsers or WSLg instead.
