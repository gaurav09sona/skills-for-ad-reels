# Brand profile: ucast.me

Read from https://ucast.me on 2026-12-05. Re-check the site before each video: copy and apps change.

## Name and voice

- Name: **ucast.me**, all lowercase. Logotype splits it as `ucast` + `.me`. Never "YouCastMe", "Ucast" or "UCast".
- The owner describes ucast.me as a **lab of applications that use AI**. The public site does not use the words "AI", "lab" or "research". Before a video says "AI lab", confirm the framing with the owner for that video.
- Tagline: "Speech, written and translated."
- Mission (site, verbatim): "ucast.me makes apps that hear speech and write it in your language: to dictate an e-mail, subtitle a talk live or learn a language with videos. One program installs and updates them on your Mac or PC."
- Footer line: "Live subtitles and translation for talks, services, classes and streams."
- Selling points: "Made on your computer" (speech is transcribed and translated on the computer, not on a server), "One program, every app", "In your language".
- Tone: plain, short, informal, addresses the viewer as "you", sentences often without a subject ("Speak and the text appears…"). No hype, no jargon.
- Languages: English (default), Portuguese, French, Spanish. Make one script per language, not a word-for-word translation.

## Lexicon (display → spoken)

| Display | Spoken | State |
|---|---|---|
| ucast.me | English: send "you-cast dot me" to the TTS (Whisper hears it as "ucast.me"; tested 2026-12-05 with Kokoro af_heart via `say-check.sh`). Other languages: ask the owner (`say-check.sh` takes the voice from `KOKORO_VOICE`, its first letter the language, but Whisper listens in English) | verified in English |
| Spokenote | ask the owner | unknown |
| Langwave | ask the owner | unknown |

Fill this before the first narration and keep it here; never guess a pronunciation.

## Apps

This table is a summary, not a source: before a script, fetch each page the film mentions and write `claims.md` (claim · URL · quoted sentence · fetch date). A claim with no quoted sentence from the live page does not go in the film.

| App | Line from the site | Page |
|---|---|---|
| ucast.me Live | "The translated subtitle, on the big screen and on every phone." Up to two languages on the big screen; the audience scans a QR code to read in the language each picks, in the phone's browser, no app to install. Shorter subtitles that keep numbers, names and negations. (No language count on the page; checked 2026-12-05.) | https://ucast.me/en/subtitles |
| Spokenote | "Speak and the text appears where you type." Hold the shortcut and speak: each sentence goes where the cursor is, in any app; stops by itself; transcribes whole audio and video files; history with search; TXT or SRT. Free up to 30 min a month. (No language count on the page; checked 2026-12-05.) | https://ucast.me/en/transcription |
| Langwave | "Learn a language with the videos you already watch." Subtitle floating over any video or app with the translation below; go back or repeat sentence by sentence; automatic pause; click a word to save it, mark sentences, export to Anki; hide the translation to check yourself. | https://ucast.me/en/langwave |
| ucast.me (desktop) | The program that installs and updates the apps. macOS 11+, Windows 10+. | https://ucast.me/en |

Plans: prices "to be announced"; "7 days with everything to try it, from the day you create your account" (the page does not say "no card"). Live Events plan adds dubbed voice, YouTube Live and a live mind map.

Audience: people who give talks, religious services, classes and streams; event organisers; people who dictate on Mac/PC; language learners who watch videos.

## Visual identity (from the site CSS)

| Token | Hex | Use |
|---|---|---|
| screen | `#080d0f` | background |
| glass / glass-2 | `#0a1012` / `#0d1517` | layered surfaces |
| panel | `#0f181b` | cards |
| line | `#22363a` (also `#1d3033`, `#2a4347`) | borders, dividers |
| phos | `#4cc3cb` | the accent: one focal word, CTA, logo ring |
| veil | `#2a9aa6` | glow, semi-transparent |
| ink / ink-2 / ink-3 | `#e9f2f3` / `#a3b8bb` / `#8ba5a8` | text |
| amber | `#e0a458` | rare warm accent (a human, a warning, a highlight) |

- Fonts: **Archivo** (headings and body) and **JetBrains Mono** (labels, kickers, URLs). Both on Google Fonts (`@remotion/google-fonts/Archivo`, `@remotion/google-fonts/JetBrainsMono`).
- Look: dark, cyan "phosphor" glow, technical and terminal-like. Logo `https://ucast.me/icon.svg`: dark disc, cyan ring, cyan centre dot, two small white satellite dots (a broadcast/orbit signal). Copy in `starter/public/logo.svg`.
- Owner preference (02/11/2026, landing page): no screenshot of the app window on the landing; the product appears through the 3D auditorium animation and text. For videos, show the product through recreated, simplified UI animated in Remotion, or real captures only when the owner asks for them for that video.
- People named on the site: none. Contact: support@ucast.me. Footage credit seen on the site: "Tears of Steel © Blender Foundation · CC BY 3.0".
