---
name: sg-tts
description: Generate speech audio (mp3) plus matching SRT subtitles from text with Microsoft Edge TTS (edge-tts, free, no API key). Use when the user says sg-tts / tts / 配音 / 生成音频 / 生成语音 / 朗读 / 文字转语音 / 念出来 / 做个音频 / 口播音频, or any workflow needs a voiceover or narration file. Chinese female voice by default; supports choosing voice, speed, pitch, and volume.
---

# sg-tts

Text → `.mp3` + `.srt` with Edge TTS. One stdlib-only script that wraps the `edge-tts` CLI (installed via Homebrew; falls back to `uvx edge-tts`):

```
python3 ~/.claude/skills/sg-tts/scripts/tts.py say "要朗读的文字" [options]
```

Prints one JSON line on stdout: `{"mp3", "srt", "voice", "duration_s", "cues", "chars"}`. Errors and retries go to stderr.

## Options

| Option | Meaning | Default |
|---|---|---|
| `TEXT` / `-f FILE` / stdin | Input text. For anything longer than a paragraph, write it to a file and use `-f`. | — |
| `-v, --voice` | Full voice name or alias (table below) | `zh-CN-XiaoxiaoNeural` (晓晓, female) |
| `-r, --rate` | Speed: multiplier `1.2` / `0.9x`, or percent `+20%` / `-10` | normal |
| `--pitch` | `-5` / `+10Hz` | normal |
| `--volume` | `+20%` | normal |
| `-o PATH` | Output base path; writes `PATH.mp3` and `PATH.srt` (extension ignored) | — |
| `-d DIR` | Output dir when `-o` not given; file name = `YYYYmmdd-HHMMSS-<first words>` | cwd |
| `--max-chars N` | Split subtitle cues at punctuation to ≤ N CJK chars (English counts half), timing split proportionally. `0` = one cue per sentence. | `18` |
| `--proxy URL` | HTTP proxy if the Edge endpoint is unreachable | — |

## Voice aliases

| Alias | Voice | Character |
|---|---|---|
| `女` `晓晓` | zh-CN-XiaoxiaoNeural | warm female, news/novel (default) |
| `晓伊` | zh-CN-XiaoyiNeural | lively female, cartoon |
| `男` `云希` | zh-CN-YunxiNeural | sunny young male, narration |
| `云扬` `新闻` | zh-CN-YunyangNeural | professional male newscaster |
| `云健` | zh-CN-YunjianNeural | passionate male, sports |
| `云夏` | zh-CN-YunxiaNeural | cute boy |
| `东北` / `陕西` | liaoning-Xiaobei / shaanxi-Xiaoni | dialect female |
| `粤语` / `台湾` | zh-HK-HiuMaan / zh-TW-HsiaoChen | Cantonese / Taiwanese female |
| `en` / `en-male` | en-US-Emma / Andrew Multilingual | English |

Full list: `tts.py voices [zh-CN|en-US|ja-JP...]`. Multilingual voices (`*MultilingualNeural`) read mixed Chinese/English well.

## How to use

1. If the user didn't name a voice or speed, use the defaults; don't ask.
2. Clean the text first: drop Markdown symbols (`#`, `*`, links, tables), emoji, and URLs — they are read aloud literally. Keep Chinese punctuation; it drives pauses and subtitle breaks.
3. Long text (articles, scripts): save to a file in the output folder and pass `-f`. edge-tts chunks internally; no length limit in practice.
4. Save next to the project the audio belongs to (`-o` or `-d`); otherwise the current directory.
5. Report the mp3/srt paths and duration. If the user wants to hear it on macOS: `afplay PATH.mp3`.

## Examples

```bash
# default female voice, 1.1x speed, into ./out
python3 ~/.claude/skills/sg-tts/scripts/tts.py say "大家好，欢迎收听。" -r 1.1 -d out

# male narrator from a script file, explicit output name
python3 ~/.claude/skills/sg-tts/scripts/tts.py say -f script.txt -v 男 -o out/ep01

# subtitles one sentence per cue
python3 ~/.claude/skills/sg-tts/scripts/tts.py say -f script.txt --max-chars 0 -o out/ep01
```

## Notes

- Needs network (Microsoft's Edge read-aloud endpoint). The script retries 3 times; if it keeps failing, try `--proxy` or check that the voice name exists.
- Edge TTS ignores SSML; style/emotion can't be set. For a cloned or custom voice, use a voice-cloning tool instead.
- To burn subtitles into a video: `ffmpeg -i in.mp4 -vf subtitles=out.srt out.mp4`. To mux audio onto a video: `ffmpeg -i in.mp4 -i out.mp3 -map 0:v -map 1:a -c:v copy -shortest out.mp4`.
