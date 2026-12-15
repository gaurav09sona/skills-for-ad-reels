# Phase 0 · Preflight the machine

Run this before Phase 1, before touching the footage, and certainly before writing application code. It exists because of one specific, repeated failure: an agent finds no Node on the machine, or finds the Next.js setup fiddly, and quietly produces a single `index.html` with a `<script>` block instead. That page cannot do what this skill promises, and the failure is not discovered until handover.

## The rule

**Next.js App Router, or stop and fix the environment. There is no acceptable fallback stack.**

Not Vite. Not Create React App. Not Astro. Not a static HTML file opened over `file://`. If you have already started building on one of those, stop, scaffold properly, and port what you have. The reasons are concrete, not stylistic:

- The engine mounts a single scroll provider above every consumer and relies on the App Router's layout tree to guarantee that ordering. Recreating it by hand is where the scroll-lock race in [failure-modes.md](failure-modes.md) comes from.
- `public/` gives the video and the still ladder a stable, origin-relative URL. A `file://` page cannot `fetch()` its own video into a blob at all, which takes out Contract 2's primary path before it starts.
- The still-frame fallback needs its images resolvable at runtime from a known base path.
- The production build is part of the handover checklist. There is no production build without a build system.

## 1. Prove the toolchain exists

Do not assume. Run it and read the output:

```bash
node -v
npm -v
```

**Required: Node 20 LTS or newer.** Next.js 15 will run on 18.18+, but 20 is the floor worth targeting, several of the verification scripts here use `fetch` and top-level await in `.mjs` without flags, and pinning to the LTS avoids a class of "works on my machine" reports.

If either command prints nothing, errors, or reports a version below 20, install Node before continuing.

| platform | install |
| --- | --- |
| Windows | `winget install OpenJS.NodeJS.LTS` (then open a **new** terminal so PATH refreshes) |
| Windows, needing multiple versions | `nvm-windows` from `github.com/coreybutler/nvm-windows`, then `nvm install lts` and `nvm use lts` |
| macOS | `brew install node`, or nvm |
| Linux | nvm, following the current install line in `github.com/nvm-sh/nvm` (it pins a version that changes, read it from the README rather than copying an old one), then `nvm install --lts` |

After installing, **open a new shell** and run `node -v` again. A stale PATH in the existing shell is the most common reason an install "didn't work."

If the machine genuinely cannot have Node installed (locked-down lab machine, no admin rights), say so plainly to the user and stop. Do not substitute a static page and present it as the same deliverable.

## 2. Scaffold

```bash
npx create-next-app@latest SITE_NAME \
  --js --app --no-src-dir --no-tailwind --no-eslint --use-npm --import-alias "@/*"
```

Flag names drift between `create-next-app` majors, and a flag the installed version does not recognise makes it fall back to interactive prompts, which will hang a non-interactive agent session. If it prompts anyway:

```bash
npx create-next-app@latest --help
```

and match the flag set to that version. Answer prompts as: JavaScript, App Router yes, `src/` no, Tailwind **no**, ESLint no, import alias `@/*`. Turbopack either way is fine.

**Tailwind must be off.** This kind of page lives on precise, hand-tuned transforms and transitions that a utility framework fights rather than helps, and the house system in [design-system.md](design-system.md) is expressed as CSS custom properties, not utility classes.

## 3. Clean the scaffold

If the target folder already had scaffolding in it, or the generator left Tailwind wiring behind despite `--no-tailwind`, remove it now. A leftover `postcss.config.mjs` or a Tailwind `@import` in `globals.css` will either fail the build or ship an unstyled page, and it is very hard to diagnose later:

```bash
rm -f postcss.config.mjs postcss.config.js tailwind.config.js tailwind.config.ts
grep -rn "tailwind" app/globals.css package.json || echo "clean"
```

Then empty `app/globals.css` of the generator's default styles entirely. Start from nothing; the house system provides the reset.

## 4. Install what the engine needs

```bash
npm i lenis
```

`@studio-freight/lenis` is deprecated. Install `lenis`.

For verification, later, in Phase 7:

```bash
npm i --no-save puppeteer-core
```

`puppeteer-core` rather than `puppeteer` because the machine almost certainly already has a Chrome or Edge binary, and downloading a second full Chromium is a slow, often-blocked step. Point `executablePath` at the installed browser instead. See [verification.md](verification.md).

## 4b. Copy the gates into the project

The two enforcement scripts live in the skill, and Phase 7 runs them from the project root. Copy them in now, while you are still thinking about setup, rather than hunting for the skill path at handover:

```bash
mkdir -p scripts
cp "$SKILL_DIR/scripts/audit-design.mjs" scripts/
cp "$SKILL_DIR/scripts/verify-video.mjs" scripts/
```

`$SKILL_DIR` is wherever this skill is installed. Add them to `package.json` so they are impossible to forget:

```json
"scripts": {
  "audit": "node scripts/audit-design.mjs",
  "verify:video": "node scripts/verify-video.mjs --url http://localhost:3000",
  "verify:video:mobile": "node scripts/verify-video.mjs --url http://localhost:3000 --mobile"
}
```

## 5. Prove the server actually serves

Starting a dev server is not evidence that it works. Fetch from it:

```bash
npm run dev &
# give it a moment to bind, then:
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000
```

A `200` means Phase 0 has passed. Anything else, fix it now, while the app is still empty and the cause is obvious.

Pick a port per project and keep it. Running several of these builds at once on port 3000 produces a confusing class of bug where a verification script screenshots a different project's site.

## 6. Record the ports and paths

Write down, in the project README, the dev port, the production port, and the absolute path to the Chrome binary used for verification. Phase 7 needs all three, and rediscovering them later wastes a pass.

## Preflight gate

Do not proceed to Phase 1 until every line is true:

- [ ] `node -v` prints 20 or newer
- [ ] `npm -v` prints a version
- [ ] a Next.js App Router app exists, with `app/layout.js` and `app/page.js`
- [ ] no Tailwind or PostCSS config remains, and `globals.css` is empty of generator defaults
- [ ] `lenis` is installed
- [ ] `scripts/audit-design.mjs` and `scripts/verify-video.mjs` are copied in and wired into `package.json`
- [ ] `curl` against the dev port returns 200
