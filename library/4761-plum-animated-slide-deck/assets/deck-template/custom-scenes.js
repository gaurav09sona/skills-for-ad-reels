/* Scenes made for this deck. Kept when the deck is rebuilt.
   S.myScene = (p, R, t, s, C, motion) => { ... };  then use "scene: myScene" in the slide script.
   R = {x, y, w, h, dark}: the area to draw in (never under the text).
   t = seconds since the slide appeared (fixed at 4 when motion is off).
   C = palette: ink, ink2, ink3, plum, plumDeep, plumDark, wash, tint, rule, page, lilac.
   Reuse S._walker(p, x, y, scale, phase, C, dark, climbing) for the lineman. */
{
  const S = window.SCENES;
  const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(1 - x, 3);

}
