// Storyboard: 1920x1080, absolute seconds. `scene` = file in ./scenes, `props` = its text.
// Keep SFX times in plan/beats.json in sync with these starts.
export const W = 1920, H = 1080, FPS = 30;
export const scenes = [
  { scene: 'hook',    start: 0,  end: 4,  props: { kicker: 'YOUR NAME  ·  YOUR COMPANY', line1: 'I built a product.', line2: 'It solves one problem.', line3: 'Here is how.' } },
  { scene: 'feature', start: 4,  end: 10, props: { clip: 'demo', num: '1', title: 'Show the\nkey feature', sub: 'One sentence about\nwhat the user sees.' } },
  { scene: 'chips',   start: 10, end: 14, props: { kicker: 'YOUR PRODUCT', line1: "Now it's", hero: 'open source.', chips: ['MIT', 'Self-hosted', 'Bring your own key'] } },
  { scene: 'end',     start: 14, end: 18, props: { line1: 'Your tagline.', hero: 'Second line.', url: 'example.com', sub: 'github.com/you/your-repo' } },
];
export const DURATION = scenes.at(-1).end;
export const captions = [
  [0.4, 3.8, 'Captions are burned in for silent autoplay.'],
  [4.3, 9.8, 'Each feature gets a recorded screen clip.'],
];
