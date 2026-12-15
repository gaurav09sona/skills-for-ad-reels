# Contributing

Thanks for helping. This repo is a Claude Code skill, so a change is usually either to the workflow text Claude follows (`SKILL.md`, `reference/`, `shorts/*.md`) or to the code it runs (`scripts/`, `template/`, `shorts/engine/`, `shorts/tools/`). If you work with a coding agent, it should read `AGENTS.md`.

## Reporting a bug

Open an issue with:

- **OS** and version. The skill is built and tested on macOS (Apple Silicon); Linux and Windows are less tested.
- **Whisper backend:** `whisperkit-cli --version` or `python3 -m pip show faster-whisper`, and the model (`large-v3` by default, or the folder you passed with `--model`).
- **Tool versions:** the first line of `ffmpeg -version`, `python3 --version`, `node --version`, and your Chrome or Chromium version.
- **What failed:** the exact command (for example `python3 $SKILL/scripts/cuts.py --project .`), or, inside Claude Code, the request you gave and the stage it was at (transcribe, rough cut, graphics, sound effects, render, reels).
- **The log:** the full terminal output. For cut problems, also `work/verify.txt`, the clip's `work/transcripts/<clip>.txt` and `work/edl.json`, plus the program time and the words around the bad join.
- **What you expected** and what happened instead.

Do not attach private footage, your creator profile (`~/.claude/video-edit/profile.md`) or API keys. A short clip that shows the problem helps most.

## Feature ideas

Open an issue (or a Discussion for open-ended ideas). Say which video type it is for (educational, talk, tutorial, Short, reel from a long video), what you want to see or hear, and add a screenshot or a reference video if you can. The README "Limits" section lists what is out of scope, such as colour grading, multi-camera edits and music videos.

## Development setup

The tools are the ones in the README: Python 3.10+, numpy, ffmpeg, Node 20+, Google Chrome or Chromium, and one Whisper backend.

```bash
# macOS (Apple Silicon)
brew install python ffmpeg node numpy whisperkit-cli
# Linux or Windows: install ffmpeg, Node 20+ and Chrome, then
python3 -m pip install numpy faster-whisper
```

Fork the repo and clone your fork. To try a branch as the real skill, check it out in `~/.claude/skills/video-edit` (the folder from the README install), then open Claude Code in a test project. There is no package to install: the Node scripts use built-in modules only.

Quick checks from the repo root (there is no test suite or CI):

```bash
python3 -m py_compile scripts/*.py shorts/tools/*.py
for f in scripts/*.mjs shorts/tools/*.mjs shorts/engine/*.js template/*.js; do node --check "$f"; done
python3 scripts/sfx.py lib --out template/sfx
python3 scripts/serve.py --project . --port 5600 &
node scripts/audit.mjs "http://127.0.0.1:5600/template/?demo" --every 0.5
```

Open http://127.0.0.1:5600/template/?demo and press Space to see the template demo.

## Testing a change on a sample clip

Record a 30-60 s clip of yourself talking, with one deliberate retake ("The main point is... The main point is that cuts land on word edges") and one long pause. Keep the test project outside the repo and outside iCloud or Dropbox.

```bash
SKILL=/path/to/your/clone
mkdir -p ~/ve-sample/src && cd ~/ve-sample
cp /path/to/clip.mov src/take-01.mov
python3 $SKILL/scripts/transcribe.py --project . src/take-01.mov --lang en
cat work/transcripts/take-01.txt
```

With whisperkit-cli you can pass a local model folder: `--backend whisperkit --model /path/to/openai_whisper-large-v3`. Then write `work/edl.json` (format in `reference/edl.md`) that drops the false start. Set `fps` to the clip's frame rate (`ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 src/take-01.mov`):

```json
{
  "fps": 30,
  "clips": { "take-01": "src/take-01.mov" },
  "items": [
    { "chapter": "Intro" },
    { "clip": "take-01", "utt": 0 },
    { "clip": "take-01", "utt": [2, 3] }
  ]
}
```

```bash
python3 $SKILL/scripts/cuts.py --project .
python3 $SKILL/scripts/build.py --project . audio video
python3 $SKILL/scripts/verify.py --project . --lang en
python3 $SKILL/scripts/loudness.py work/prog.wav
```

For graphics and the final render:

```bash
cp -R $SKILL/template scene
python3 $SKILL/scripts/serve.py --project . --port 5600 &      # http://127.0.0.1:5600/scene/
python3 $SKILL/scripts/build.py --project . video --final
node $SKILL/scripts/audit.mjs http://127.0.0.1:5600/scene/ --every 0.5
node $SKILL/scripts/render.mjs "http://127.0.0.1:5600/scene/?src=../work/prog-final.mp4" --out out/frames --workers 4 --dpr 1
python3 $SKILL/scripts/mix.py --project . --video out/frames --out out/FINAL.mp4
python3 $SKILL/scripts/loudness.py out/FINAL.mp4
```

The template's beats look for phrases from its demo (`at('This scene')` and others). Your clip does not say them, and `render.mjs` refuses to render while phrases are missing: replace the beats in `scene/script.js` with phrases from your clip, or remove them.

Run the sample on `main` and on your branch and compare the length and cut count printed by `cuts.py`, `work/verify.txt` and the loudness numbers. Then watch and listen: the scripts measure, but a person still has to hear the joins. For reel changes, follow `shorts/SHORTS.md` on a long video you own; `shorts/examples/topic-reel/README.md` lists what a reel needs that the repo does not ship.

## Pull requests

- One topic per PR. Small PRs are easier to review.
- Describe what changed, why, and how you tested it (OS, Whisper backend, commands, sample or real footage). Say what you could not test.
- Keep the docs in step: a new or changed script or flag goes into its usage text, the `SKILL.md` "Scripts" table or the right `reference/` or `shorts/` file, and the README "What is inside" block. If both README sections describe it, update the Turkish one too, or say in the PR that it needs a translation.
- Keep `SKILL.md` short and its frontmatter (`name: video-edit`, `description:`) intact.
- Discuss new Python or Node dependencies before adding them.
- Never commit footage, renders, `work/` or `out/` folders, Mixkit sound files, third-party logos, creator profiles or API keys.
- For changes to picture or sound, attach a still, a short clip or before/after numbers.

## License

The project is MIT licensed (see `LICENSE`). By contributing you agree that your contribution is released under the same license.

## Türkçe özet

- **Hata bildirimi:** Issue açın; işletim sistemi, Whisper altyapısı ve sürümü (`whisperkit-cli --version` ya da `python3 -m pip show faster-whisper`), `ffmpeg -version` ilk satırı, Node ve Chrome sürümü, hata veren komut ya da Claude Code'a verdiğiniz istek ve tam terminal çıktısını ekleyin. Kesim sorunlarında `work/verify.txt`, ilgili transcript `.txt` dosyası ve `work/edl.json` çok yardımcı olur. Özel görüntü, profil dosyası ya da API anahtarı paylaşmayın.
- **Özellik fikri:** Issue ya da Discussion açın; hangi video türü için olduğunu ve ne görmek ya da duymak istediğinizi yazın.
- **Kurulum:** README'deki araçlar (Python 3.10+, numpy, ffmpeg, Node 20+, Chrome, bir Whisper). Test paketi yok; yukarıdaki hızlı kontrolleri ve `?demo` şablonunu çalıştırın.
- **Örnek klip testi:** İçinde bilerek bir tekrar ve uzun bir duraksama olan 30-60 sn'lik bir klip çekin, repo dışında bir klasörde `transcribe`, `cuts`, `build`, `verify`, `loudness` adımlarını çalıştırın, sonuçları `main` ile karşılaştırın ve birleşimleri kulakla dinleyin.
- **PR:** Her PR tek konu; neyi, neden değiştirdiğinizi ve nasıl test ettiğinizi yazın. Dokümanları (SKILL.md tablosu, README'nin İngilizce ve Türkçe bölümleri) güncel tutun, `SKILL.md` frontmatter'ını bozmayın, medya, render, Mixkit dosyası, logo, profil ya da anahtar commit etmeyin.
- **Lisans:** MIT. Katkınız aynı lisansla yayınlanır.
