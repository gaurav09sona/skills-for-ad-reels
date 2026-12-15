import timelineJson from '../data/timeline.json';
import registrationJson from '../data/registration.json';
import configJson from '../data/film.config.json';

export type Registration = {
  src: string;
  w: number;
  h: number;
  apex: [number, number];
  scale: number;
  apexX: number;
  ink: 'light' | 'dark';
};

export type ShotSlot = {id: string; act: string; from: number; to: number};
export type TextBeat = {
  text: string;
  from: number;
  to: number;
  morph?: {from: string; start: number; frames: number};
};

export const timeline = timelineJson as typeof timelineJson & {
  shots: ShotSlot[];
  texts: TextBeat[];
};
export const registration = registrationJson as unknown as Record<string, Registration>;
export const config = configJson;

export const W = timeline.width;
export const H = timeline.height;
// Radius of the shared horizon arc in output pixels (sagitta over the half width).
export const ARC_RADIUS = (W / 2) ** 2 / (2 * config.apex.sagitta * H);
