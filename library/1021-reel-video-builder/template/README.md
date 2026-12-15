# Template project

This is the project you run. The main guide is `../README.md`; the file format is in `../references/spec.md`.

```
npm install
npm run doctor     check Node, ffmpeg, fonts
npm run lint       validate reel.json, captions, safe zones
npm run stills     stills/reel/contact.png
npm run estimate   timings without audio (silent video)
npm run tts -- --voice hi-IN-SwaraNeural   optional free voiceover (pip install edge-tts)
npm run sync       timings and audio from audio/01..NN.*
npm run render     out/reel.mp4
npm run build      lint then render
```

Another spec: add `--spec examples/hindi.json` (for example `node render.mjs --spec examples/hindi.json`; npm scripts accept `-- --spec examples/hindi.json`).
Faster drafts: set `video.width` 720 and `video.height` 1280, or `node render.mjs --preset veryfast --crf 23`.
Replace `assets/logo.png` (placeholder) with your own logo.
