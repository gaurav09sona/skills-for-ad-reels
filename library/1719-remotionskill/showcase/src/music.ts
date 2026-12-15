import {FPS} from "./tokens";

/** Trailer score: 108 BPM cinematic — cuts land on phrase boundaries */
export const BPM = 108;
export const BEAT_FRAMES = Math.round((60 / BPM) * FPS); // 15 @ 30fps

export const beat = (n: number) => n * BEAT_FRAMES;
