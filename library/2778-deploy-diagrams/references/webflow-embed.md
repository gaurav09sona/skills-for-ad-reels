# Webflow embed authoring, minify & publish

The diagrams live in Webflow **HTML Code Embeds**. Webflow's headless Data API is
how you write them (the Designer connection is often unavailable). This file
covers the quote-safe authoring discipline, the minify step, finding the right
embed, pushing code, and the staging-only publish rule.

## Table of contents
1. Why a self-contained embed (and namespacing)
2. Quote-safe authoring — the rules and the why
3. Minify
4. Find the target embed
5. Push the code
6. Publish — staging only
7. Creating a brand-new embed element
8. Verifying without access to the live site

---

## 1. Why a self-contained embed (and namespacing)

Webflow's class-based CSS parser rejects descendant/nested selectors (e.g.
`.a svg`) and won't host `<style>`/`@keyframes`/`<script>`. A single Code Embed
containing its own inline `<style>` + `<script>` sidesteps all of that: the
browser renders it verbatim, so you get full CSS/SMIL/JS freedom in one element.

Because the embed shares the page with unknown Webflow styles, **namespace every
class and id** with a short token unique to the diagram (`sigx-`, `lpx-`, `pf-`).
This prevents the page's CSS from leaking in and prevents two embeds from
colliding. Scope the intro CSS under the wrapper class too (`.sigx * {…}`).

## 2. Quote-safe authoring — the rules and the why

**The goal:** the entire embed string drops into a JSON tool-call value with zero
escaping, so nothing breaks in transit and diffs stay readable. To get there, the
file must contain **no double-quote characters and no backslashes anywhere.**

Rules, applied from the first keystroke:

- **HTML attributes:** single-quote them (`class='sigx-vp'`), or leave unquoted
  when the value has no spaces (`class=sigx-note`, `viewBox='0 0 1000 440'` still
  needs quotes because of spaces — use single).
- **JS strings:** single quotes only (`'#5B61E0'`, `'stroke-width'`).
- **No template literals** (backticks are fine char-wise, but avoid `${}`; build
  strings with `+`). No regex literals with escapes. No `\n`, `\t`, `\uXXXX`
  inside the *file*.
- **Special characters in markup:** use HTML entities — `&middot;` (·),
  `&#8230;` (…), `&rarr;` (→), `&#8635;` (↻). They're plain ASCII in the file.
- **Special characters in JS strings:** two options. Prefer building text from
  entities via `innerHTML` on a wrapper; or, if the character must appear in a
  `textContent` string, insert it as a literal UTF-8 character in the source and
  let the minifier keep it — but then convert that one character to a `\uXXXX`
  escape **only in the JSON tool-call value at push time** (e.g. the middle dot
  becomes `·`). That backslash exists solely in the tool-call JSON, never in
  the saved file, so the "no backslashes in the file" rule still holds and the
  minifier's assert still passes.

Why bother: these embeds are large (5–9 KB). One stray `"` or `\` inside a
JSON string value silently corrupts the push or forces fragile escaping. Authoring
clean from the start makes the push a copy-paste with no surprises.

## 3. Minify

Author the source multi-line and readable (`*.src.html`), then flatten it to one
line for the `code` value. Use `scripts/minify_embed.js`:

```bash
node scripts/minify_embed.js path/to/diagram.src.html path/to/diagram.min.txt
```

It trims each line, drops empties, joins with a single space, collapses double
spaces, writes the `.min.txt`, and asserts **no `"` and no `\`**. Joining with a
space (not empty) is deliberate: it can't accidentally weld two JS tokens
together, and whitespace is harmless in HTML/CSS/JS. Comments (`//`) would break
single-line JS — so don't use line comments in the source; use `/* */` or none.

If the assert reports a double-quote or backslash, fix the **source** to obey the
rules, then re-minify. Never hand-edit the minified file.

## 4. Find the target embed

Embeds all report as `type: HtmlEmbed` with no distinguishing name in the tree,
so identify by content:

1. `data_element_tool` → `query_elements` with `element_filter:{type:'HtmlEmbed'}`
   to list them.
2. For each candidate, read its code: `data_element_settings_tool` →
   `get_settings` (`type:'query_settings'`, `queries:[{key:'code'}]`). This can be
   large; if the combined result exceeds the tool limit it's saved to a file —
   grep that file for your namespace token (`sigx`, `lpx-`, `pf-grid`) and note
   the surrounding element order to map token → element id.

Keep a note of which element id holds which diagram; you'll reuse it on every
edit.

## 5. Push the code

```
data_element_settings_tool → set_settings
  operations:[{ element_id:{component:<pageId>, element:<embedElementId>},
    settings:[{ key:'code', static_text:{ value:'<the full minified one-liner>' }}]}]
```

The `value` is the entire minified block. Apply the one `\uXXXX` substitution for
any non-ASCII char here (see rule 2). Success returns `applied_keys:['code']`.

## 6. Publish — staging only

**Never** touch production custom domains unless the user explicitly asks. The
standing rule for this site is: publish to the Webflow subdomain only.

```
data_sites_tool → publish_site
  site_id:<siteId>
  publishToWebflowSubdomain:true
  customDomains:[]              // empty — production deploy.finance stays untouched
```

Publishing the site pushes all pages to the staging subdomain; that's fine —
production domains are excluded because `customDomains` is empty. Confirm the
response shows `customDomains:[]` and `publishToWebflowSubdomain:true`.

## 7. Creating a brand-new embed element

If the diagram is new (no existing embed to overwrite):

1. `data_element_builder` → create one `HtmlEmbed` at the desired location
   (`parent_element_id` + `creation_position`; e.g. append into the section's
   inner block, or `prepend` to `body` for a global style like smooth-scroll).
2. Then set its `code` via `set_settings` as in step 5.

Small global CSS (like `html{scroll-behavior:smooth}`) is just a tiny embed
prepended to `body` with a `<style>` inside — same mechanism.

## 8. Verifying without access to the live site

The cloud sandbox cannot reach `*.webflow.io` (tunnel/robots restrictions), so
you cannot screenshot the published page. Verify the **identical** embed block
locally with Playwright instead (`scripts/screenshot.js`) — the code you render
locally is byte-for-byte what you push, so a correct local render means a correct
live render. Do this *before* pushing, and again mentally diff the minified
string against the source you verified.
