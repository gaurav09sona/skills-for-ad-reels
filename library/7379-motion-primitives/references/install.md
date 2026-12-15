# Installation

Mirrors <https://motion-primitives.com/docs/installation>, expanded with the failure modes that
page leaves out.

## The four required pieces

### 1. Tailwind CSS

Components are styled entirely with Tailwind utility classes plus arbitrary-property syntax
(`[--spread:2px]`, `[perspective:500px]`, `[backface-visibility:hidden]`). Both v3 and v4 support
all of it — no plugin needed.

**Tailwind v4** (what the upstream repo uses):

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npm i -D tailwindcss @tailwindcss/postcss postcss
```

```css
/* app/globals.css */
@import 'tailwindcss';
```

If the project toggles dark mode with a class (next-themes, a `<html class="dark">` toggle),
v4 needs this or every `dark:` rule in `TextShimmer` / `TextShimmerWave` silently no-ops:

```css
@custom-variant dark (&:where(.dark, .dark *));
```

**Tailwind v3**: standard `tailwind.config.ts` with `darkMode: 'class'` and `content` covering
wherever the components land (`./components/**/*.{ts,tsx}`).

### 2. Motion

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npm i motion
```

Every component imports from `motion/react`. `motion` v11+ is the current package; `framer-motion`
is the old name for the same library.

- Project has neither → install `motion`.
- Project already has `framer-motion` → **don't** add `motion`. Two copies of the animation
  runtime means `layoutId` handoffs (used by `TextMorph`, `MorphingDialog`) break across the
  boundary. Rewrite the import in each copied file:
  `sed -i "s|'motion/react'|'framer-motion'|g" components/motion-primitives/*.tsx`
- Types like `Transition`, `Variants`, `MotionProps` come from the same entry point.

### 3. The `cn` utility

Every component does `import { cn } from '@/lib/utils'`.

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npm i clsx tailwind-merge
```

```ts
// lib/utils.ts
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
```

(Also at `assets/lib/utils.ts` in this skill.) If the project already has a `cn` somewhere else,
either re-export it from `lib/utils.ts` or rewrite the import in the copied components — pick one
and be consistent.

### 4. Path alias

`@/lib/utils` requires:

```jsonc
// tsconfig.json
{ "compilerOptions": { "paths": { "@/*": ["./*"] } } }   // or ["./src/*"]
```

Next.js scaffolds this. Vite does **not** — it also needs the bundler side:

```ts
// vite.config.ts
import path from 'node:path';
export default defineConfig({
  resolve: { alias: { '@': path.resolve(__dirname, './src') } },
});
```

Symptom of a missing alias: `Failed to resolve import "@/lib/utils"` at build/dev time, while the
editor looks fine.

### 5. Icons (only if the component needs them)

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npm i lucide-react
```

None of the text primitives need it. Dock, Carousel, Toolbar, Accordion examples do.

## Adding components

### Option A — copy from this skill (offline, deterministic)

```bash
mkdir -p components/motion-primitives
cp ~/.claude/skills/motion-primitives/assets/components/text-effect.tsx components/motion-primitives/
```

Vendored here: `text-effect`, `text-loop`, `text-morph`, `text-roll`, `text-scramble`,
`text-shimmer`, `text-shimmer-wave`, `spinning-text`, `sliding-number`, `animated-number`,
`animated-group`, `in-view`.

### Option B — official CLI

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npx motion-primitives@latest add text-effect
NODE_OPTIONS=--dns-result-order=ipv4first npx motion-primitives@latest list
```

Creates `components/motion-primitives/`, downloads the file, detects npm/yarn/pnpm from the lock
file and installs that component's deps.

### Option C — shadcn registry

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npx shadcn@latest add "https://motion-primitives.com/c/text-effect.json"
```

Items are `registry:ui`, so they land in whatever `aliases.ui` points at in `components.json`
(usually `components/ui/`). Requires an existing `components.json`. Registry index for browsing:
`https://motion-primitives.com/c/registry.json`.

### Option D — manual

Every component's source is on its docs page under "Installation → Manual", e.g.
`https://motion-primitives.com/docs/text-effect#installation`. Note the site 403s automated
fetchers — pull from `raw.githubusercontent.com/ibelick/motion-primitives/main/components/core/<name>.tsx`
instead.

## Verify the install

```bash
NODE_OPTIONS=--dns-result-order=ipv4first npm run build
```

Type-check catches the two things lint won't: an unresolved `@/lib/utils` alias, and `children`
typed `string` receiving JSX.

## Extra deps by component

| Component | Beyond `motion` |
|---|---|
| `infinite-slider`, `toolbar-expandable`, `sliding-number` | `react-use-measure` |
| `dock`, `toolbar-*`, `carousel`, `accordion` examples | `lucide-react` |
| everything else | none |
