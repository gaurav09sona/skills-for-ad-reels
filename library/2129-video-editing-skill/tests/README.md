# Developer smoke tests

These need synthetic media in `tests/footage/` (git-ignored). Generate it with ffmpeg:

    ffmpeg -f lavfi -i testsrc2=size=1920x1080:rate=30:duration=12 -f lavfi -i sine=frequency=440:duration=12 -shortest footage/synthetic_a.mp4
    ffmpeg -f lavfi -i smptehdbars=size=1920x1080:rate=30:duration=8 -f lavfi -i sine=frequency=660:duration=8 -shortest footage/synthetic_b.mp4
    ffmpeg -f lavfi -i sine=frequency=220:duration=30 -af volume=0.3 footage/music_test.mp3

Run from this folder:

    uv run --frozen --project ../scripts python smoke_capcut.py            # build only (prints tracks + warnings)
    uv run --frozen --project ../scripts python smoke_capcut.py --write    # write vedit_test_01 into CapCut (CapCut closed)
    uv run --frozen --project ../scripts python smoke_render.py            # 540p preview -> out/preview.mp4

Setup, updates and the launchers install from the lockfiles as shipped (`uv --frozen`, `npm ci`). After changing
`scripts/pyproject.toml` or `mg/renderer/package.json`, refresh the lockfile (`uv lock --project scripts`, or
`npm install` in `mg/renderer`) and commit it with the change.

v2 phase checks (from the skill root, on copies of the E2E project in `tests/footage/e2e`):

    scripts/.venv/Scripts/python.exe tests/test_v2.py
    scripts/.venv/Scripts/python.exe tests/test_phase2.py [--render] [--net]
    scripts/.venv/Scripts/python.exe tests/test_port.py                       # ffmpeg-skill port: footage, delivery,
                                                                              # clean-up FX, audio, extras (~10 min)
    scripts/.venv/Scripts/python.exe tests/test_phase8.py [--deep]          # v2.1 P8: QA checks vs planted faults
    scripts/.venv/Scripts/python.exe tests/test_phase9.py [--render]        # v2.1 P9: effects library, cards, HyperFrames add-on
    scripts/.venv/Scripts/python.exe tests/test_phase10.py [--only part]    # v2.1 P10: sampler, scores, drops, sfx, voice check, separation, VoiceStudio, dub
    scripts/.venv/Scripts/python.exe tests/test_phase12.py [--render] [--cli]  # v2.1 P12: HyperFrames blocks in vedit's renderer
                                                                              # (--cli: SSIM against the CLI, network)
    scripts/.venv/Scripts/python.exe tests/test_phase11.py [--render]       # v2.1 P11: catalog, footage looks, collage, reel, transitions, remake,
                                                                              # Moni (rig, lip sync, perform, sticker)
    scripts/.venv/Scripts/python.exe tests/test_phase7.py [--render] [--only port|split|grammar|screen]
                                                                              # v2.1 P7: port update, J/L cuts,
                                                                              # grammars, screen recordings
    scripts/.venv/Scripts/python.exe tests/test_phase3.py [--full] [--apps]   # hand-offs; --apps uses portable
                                                                              # Shotcut/LosslessCut in .cache/tools
