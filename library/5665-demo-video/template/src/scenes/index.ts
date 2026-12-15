import type { ComponentType } from "react";
import type { SceneProps } from "./scene.types";
import { TextScene } from "./TextScene";

/** The scene names script.md headings can use. An unknown name shows the section's text. */
export const SCENES: Record<string, ComponentType<SceneProps>> = {
  text: TextScene,
};

export const getScene = (name: string) => SCENES[name] ?? TextScene;
