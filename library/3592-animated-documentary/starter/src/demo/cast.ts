// Demo cast. A character = an outfit (colours + silhouette props). Real people are recognised by silhouette props only
// (hair shape, glasses, signature jacket), never a traced likeness. Keep each outfit identical in every scene.
import type { HOutfit } from "../engine/rig";
export const BOSS: HOutfit = { jacket: "#5f6a3e", pants: "#5f6a3e", shoes: "#2a2420", shirt: "#c8c0a0", tie: "#4a4a30", hat: "cap", hatCol: "#59633a",
  hairStyle: "bald", stache: "walrus", stacheCol: "#d2d2d6", medals: true, buttons: "#e8c45a", belt: "#4a3a26", build: "stout" };
export const INVENTOR: HOutfit = { jacket: "#7a4e30", pants: "#3a3640", shoes: "#2a1e18", shirt: "#f2efe6", tie: "#2a2a3a", hat: "fedora", hatCol: "#6e5038",
  hair: "#2a1e18", hairStyle: "slick", stache: "pencil", build: "lanky" };
