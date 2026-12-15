// Bundled by `toolkit.mjs setup vhs` against the cached vhs-productions clone (MIT, © Dmitry Kurash).
// A pure-function wrapper over its WebGL 2 engine, for the skill's post pass (vhs-post in render.mjs):
//   const fx = VHS.open('#A13?track=0.3', 1920, 1080)
//   const canvas = fx.at(t, picture, before)   // t = seconds of look time; any order, same t → same pixels
// Only shader filters that need nothing but the picture handed in: no browser filters (React/Remotion),
// no transitions or rooms (they need the library's own sample footage and photographs).
import { buildStack, ENGINE_EFFECTS } from "./app/src/engine/effects";
import { needsOf, pagePlan } from "./app/src/engine/drive";
import { inputs, type Pictures } from "./app/src/engine/frame";
import { getStage, NO_FLOAT } from "./app/src/engine/stage";
import { FOOTAGE } from "./app/src/footage";
import * as S from "./app/src/stack";
import type { EffectMeta, FootageDef, Layer } from "./app/src/types";

const META: EffectMeta[] = ENGINE_EFFECTS.map(({ build: _b, recipe: _r, transition: _t, ...meta }: any) => meta);
const catalog = S.makeCatalog(META, FOOTAGE);
const CLOCK = 30; // the engine's frames per second

function open(address: string, width: number, height: number) {
  const parsed: any = S.parseAddress(catalog, address.startsWith("#") ? address : "#" + address);
  if (!parsed) throw new Error(`not a look address: ${address}`);
  const { screen } = parsed;
  const ids: string[] = S.sideIds(catalog, screen.ids, "engine");
  const dropped: string[] = screen.ids.filter((id: string) => !ids.includes(id));
  if (!ids.length) throw new Error(`no shader filters in ${address}; browser filters are not supported`);
  const layers = ids.map((id) => {
    const effect = catalog.byId.get(id)!;
    return { effect, params: S.settingsOf(effect, screen.params[id]) } as Layer;
  });
  const footage: FootageDef = {
    id: S.UPLOAD, label: "film frames", kind: "upload", clip: "", fps: CLOCK, aspect: width / height,
    upload: { file: null as unknown as File, url: "blob:film", width, height, duration: 3600, audio: false },
  };
  const built = buildStack(layers, footage);
  const needs = needsOf(built, footage, 1000);
  if (needs.places.length || needs.footage.length)
    throw new Error(`${address} needs the library's own footage or photographs (a transition or a room); pick a look without one`);
  const stage = getStage(width, height);
  if (built.float && !stage.float) throw new Error(NO_FLOAT);
  let picture: TexImageSource | null = null, before: TexImageSource | null = null;
  const pictures: Pictures = { frame: () => picture, before: () => before, started: () => true };
  const at = (t: number, pic: TexImageSource, bef: TexImageSource | null) => {
    picture = pic; before = bef ?? pic;
    const input = inputs(pagePlan(built, t * CLOCK, width, height), () => false, pictures);
    if ("wait" in input) throw new Error(`the look could not draw t=${t}`);
    stage.engine.render(input);
    return stage.canvas;
  };
  return { ids, dropped, at };
}

(window as any).VHS = { open, looks: META.map((m: any) => ({ id: m.id, name: m.name, group: m.group })) };
