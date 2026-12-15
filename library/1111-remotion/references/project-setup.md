# Project setup

## Create a new project

```bash
npx create-video@latest
```

Interactive picker — templates include Hello World, Blank, JavaScript, TikTok, Audiogram, Three.js, Stargazer, Remix. Choose the closest fit; you can always strip what you don't need.

## Existing repo: add Remotion

```bash
npm install remotion @remotion/cli @remotion/bundler @remotion/renderer
```

Add to `package.json`:

```json
{
  "scripts": {
    "studio": "remotion studio",
    "build": "remotion render",
    "render": "remotion render"
  }
}
```

## File layout

```
my-video/
├── public/                      # static assets — Img, Audio, Video src
├── src/
│   ├── index.ts                 # entry: registerRoot(RemotionRoot)
│   ├── Root.tsx                 # registers all <Composition>s
│   └── compositions/
│       ├── Intro.tsx
│       └── Outro.tsx
├── remotion.config.ts
├── package.json
└── tsconfig.json
```

`src/index.ts`:

```ts
import { registerRoot } from "remotion";
import { RemotionRoot } from "./Root";

registerRoot(RemotionRoot);
```

`src/Root.tsx`:

```tsx
import { Composition } from "remotion";
import { Intro } from "./compositions/Intro";

export const RemotionRoot = () => (
  <>
    <Composition
      id="Intro"
      component={Intro}
      durationInFrames={150}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{ title: "Hello" }}
    />
  </>
);
```

## remotion.config.ts

Global defaults — codec, image format, concurrency, browser executable. The most common knobs:

```ts
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");       // or "png" for transparency
Config.setOverwriteOutput(true);
Config.setConcurrency(8);
Config.setPixelFormat("yuv420p");
Config.setCodec("h264");
Config.setCrf(18);

// Webpack overrides (Tailwind, MDX, etc.)
Config.overrideWebpackConfig((current) => ({
  ...current,
  module: { ...current.module, rules: [...] },
}));
```

CLI flags override config values for that single render.

## TypeScript props

Type your composition props with a Zod schema for runtime validation + Studio prop editor UI:

```tsx
import { Composition } from "remotion";
import { z } from "zod";

const schema = z.object({
  title: z.string(),
  count: z.number().min(0).max(100),
});

export const RemotionRoot = () => (
  <Composition
    id="Demo"
    component={Demo}
    durationInFrames={120}
    fps={30}
    width={1920}
    height={1080}
    schema={schema}
    defaultProps={{ title: "Hello", count: 10 }}
  />
);
```

The Studio renders a form for the props sidebar, and invalid `--props` JSON fails fast at render time.

## Tailwind

```bash
npm install -D tailwindcss postcss autoprefixer @remotion/tailwind-v4
```

Add to `remotion.config.ts`:

```ts
import { enableTailwind } from "@remotion/tailwind-v4";
Config.overrideWebpackConfig(enableTailwind);
```

Then import `tailwind.css` from your entry. Use Tailwind exactly like in a Next.js project.

## Commands

| Command | What |
|---|---|
| `npx remotion studio` | Live preview studio at `http://localhost:3000` |
| `npx remotion render <id>` | Render a composition to MP4 |
| `npx remotion still <id>` | Render single frame as image |
| `npx remotion preview <id>` | Headless preview (no UI) |
| `npx remotion compositions` | List all registered composition IDs |
| `npx remotion lambda ...` | Cloud-render subcommands |
| `npx remotion upgrade` | Upgrade all `@remotion/*` packages in lockstep |

**Always use `remotion upgrade`**, not `npm update`. Remotion packages must match versions exactly.
