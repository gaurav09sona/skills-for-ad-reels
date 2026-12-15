/**
 * Builds the video's inputs from script.md:
 * - transcribes each recorded section in public/audio/ (cached in transcripts/ until the audio changes),
 * - times every cue from the transcript, or estimates it while a section is unrecorded,
 * - snapshots the app data the scenes show (snapshot.ts), so every frame renders the same real data.
 */
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import type { Timeline, TimelineSection } from "../src/timeline.ts";
import { estimateDurationMs, locateCues, parseScript, type ScriptSection } from "./script.ts";
import { buildSnapshot } from "./snapshot.ts";
import { transcribeAudio, type Transcript } from "./transcribe.ts";

const VIDEO_DIR = join(import.meta.dirname, "..");
const SCRIPT_FILE = join(VIDEO_DIR, "script.md");
const AUDIO_DIR = join(VIDEO_DIR, "public/audio");
const TRANSCRIPTS_DIR = join(VIDEO_DIR, "transcripts");
const GENERATED_DIR = join(VIDEO_DIR, "src/generated");
const AUDIO_EXTENSIONS = [".wav", ".m4a", ".mp3", ".aac"];

const findAudio = (id: string) => readdirSync(AUDIO_DIR).find((file) => AUDIO_EXTENSIONS.some((ext) => file === `${id}${ext}`)) ?? null;

/** Reuses the saved transcript unless the audio is newer. */
const getTranscript = async (id: string, audioFile: string): Promise<Transcript> => {
  const audioPath = join(AUDIO_DIR, audioFile);
  const transcriptPath = join(TRANSCRIPTS_DIR, `${id}.json`);
  if (existsSync(transcriptPath) && statSync(transcriptPath).mtimeMs >= statSync(audioPath).mtimeMs) {
    return JSON.parse(readFileSync(transcriptPath, "utf8")) as Transcript;
  }
  console.log(`Transcribing ${audioFile}…`);
  const transcript = await transcribeAudio(id, audioPath);
  writeFileSync(transcriptPath, `${JSON.stringify(transcript, null, 2)}\n`);
  return transcript;
};

const toTimelineSection = async (section: ScriptSection): Promise<TimelineSection> => {
  const audioFile = findAudio(section.id);
  const transcript = audioFile ? await getTranscript(section.id, audioFile) : null;
  const durationMs = transcript?.durationMs ?? estimateDurationMs(section);
  const { cues, unmatched } = locateCues(section, transcript?.words ?? null, durationMs);
  if (unmatched.length > 0) console.warn(`${section.id}: cues ${unmatched.join(", ")} not heard as scripted; placed by word position.`);
  const { id, scene, arg, text } = section;
  return { id, scene, arg, text, audio: audioFile && `audio/${audioFile}`, durationMs, cues };
};

const writeJson = (file: string, data: unknown) => writeFileSync(join(GENERATED_DIR, file), `${JSON.stringify(data)}\n`);

mkdirSync(GENERATED_DIR, { recursive: true });
const sections = parseScript(readFileSync(SCRIPT_FILE, "utf8"));
const timeline: Timeline = { sections: [] };
for (const section of sections) timeline.sections.push(await toTimelineSection(section));
writeJson("timeline.json", timeline);
writeJson("snapshot.json", await buildSnapshot(sections));

const totalMs = timeline.sections.reduce((sum, section) => sum + section.durationMs, 0);
const recorded = timeline.sections.filter((section) => section.audio).length;
console.log(`${sections.length} sections, ${recorded} recorded, ${(totalMs / 1000).toFixed(1)}s.`);
