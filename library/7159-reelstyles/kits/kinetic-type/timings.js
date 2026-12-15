// timings.js: word-level timings of the voice track, [{word, start, end}] in seconds (what Whisper, `npx hyperframes transcribe
// audio/voice.wav --json` or ElevenLabs alignment give). Make it with: node tools/timings.mjs words.json > timings.js
// null = no voice file yet: engine/story.js spreads each shot's `sub` over the shot instead.
const TIMINGS = null;
