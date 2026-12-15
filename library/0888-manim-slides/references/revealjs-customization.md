# RevealJS customization

This reference covers `manim-slides convert --to=html` (RevealJS) options at depth. The authoritative source is `manim-slides convert --to=html --show-config`; this file mirrors the v5.6.0 enum.

## Discovering options

```bash
manim-slides convert --to=html --show-config        # all -c options + defaults
manim-slides convert --to=html --show-template      # default Jinja2 template
```

## `-c key=value` options (alphabetical)

The `RevealJS` Pydantic model in `manim_slides/convert.py` enumerates every option. Below is the v5.6.0 set, grouped by purpose.

### Layout / scaling

| Key             | Default   | Notes                                                |
|-----------------|-----------|------------------------------------------------------|
| `width`         | `100%`    | Slide width.                                         |
| `height`        | `100%`    | Slide height.                                        |
| `margin`        | `0.04`    | Slide-edge margin (fraction of viewport).            |
| `min_scale`     | `0.2`     | Min auto-scale factor.                               |
| `max_scale`     | `2.0`     | Max auto-scale factor.                               |
| `disable_layout`| `false`   | Disable RevealJS auto-layout (advanced).             |

### Navigation / UI

| Key                    | Default       | Notes                                                              |
|------------------------|---------------|--------------------------------------------------------------------|
| `controls`             | `false`       | Show on-screen arrows.                                             |
| `controls_tutorial`    | `true`        | Animate the arrows once on load to hint navigation.                |
| `controls_layout`      | `bottom-right`| `bottom-right` or `edges`.                                          |
| `controls_back_arrows` | `faded`       | `faded` / `hidden` / `visibly`.                                     |
| `progress`             | `false`       | Progress bar.                                                      |
| `slide_number`         | `false`       | `false` / `true` / `h.v` / `h/v` / `c` / `c/t`.                     |
| `show_slide_number`    | `all`         | `all` / `print` / `speaker`.                                        |
| `keyboard`             | `true`        | Enable keyboard nav.                                                |
| `keyboard_condition`   | `null`        | `focused` to require focus.                                         |
| `touch`                | `true`        | Enable touch nav.                                                  |
| `mouse_wheel`          | `false`       | Advance on mouse wheel.                                            |
| `overview`             | `true`        | Press `Esc` for grid overview.                                     |
| `help`                 | `true`        | Press `?` for help.                                                |
| `pause`                | `true`        | Press `B` to pause.                                                |
| `navigation_mode`      | `default`     | `default` / `linear` / `grid`.                                     |
| `shuffle`              | `false`       | Random slide order.                                                |
| `embedded`             | `false`       | Embeddable (no full-page styling).                                 |
| `rtl`                  | `false`       | Right-to-left.                                                     |

### Transitions / animation

| Key                       | Default     | Notes                                                              |
|---------------------------|-------------|--------------------------------------------------------------------|
| `transition`              | `none`      | `none` / `fade` / `slide` / `convex` / `concave` / `zoom`.           |
| `transition_speed`        | `default`   | `default` / `fast` / `slow`.                                         |
| `background_transition`   | `none`      | Same enum as `transition`.                                           |
| `auto_animate`            | `true`      | Animate matched elements between adjacent slides.                   |
| `auto_animate_matcher`    | `null`      | Custom matcher function (JS).                                        |
| `auto_animate_easing`     | `ease`      |                                                                    |
| `auto_animate_duration`   | `1.0`       | Seconds.                                                             |
| `auto_animate_unmatched`  | `true`      |                                                                    |
| `auto_animate_styles`     | `[...]`     | CSS list (defaults documented upstream).                             |
| `fragments`               | `true`      |                                                                    |
| `fragment_in_url`         | `true`      |                                                                    |
| `auto_slide`              | `0`         | ms; 0 = no auto-advance.                                             |
| `auto_slide_stoppable`    | `true`      |                                                                    |
| `auto_slide_method`       | `null`      |                                                                    |
| `default_timing`          | `null`      | Default ms per slide.                                                |

### Notes / speaker view

| Key             | Default       | Notes                                                  |
|-----------------|---------------|--------------------------------------------------------|
| `show_notes`    | `false`       | Show notes inline; otherwise only in speaker view.     |

### Hash / URLs

| Key                          | Default | Notes                                       |
|------------------------------|---------|---------------------------------------------|
| `hash`                       | `false` | Update URL hash on slide change.            |
| `hash_one_based_index`       | `false` | Use 1-based slide indices in the hash.      |
| `respond_to_hash_changes`    | `false` | Listen to hash changes from outside.        |
| `jump_to_slide`              | `true`  | Allow `?slide=N` jumps.                     |
| `history`                    | `false` | Push to browser history per slide.          |

### Performance

| Key                              | Default | Notes                                   |
|----------------------------------|---------|-----------------------------------------|
| `view_distance`                  | `3`     | Slides preloaded in each direction.     |
| `mobile_view_distance`           | `2`     | Same on mobile.                         |
| `display`                        | `block` | CSS `display`.                          |
| `hide_inactive_cursor`           | `true`  |                                         |
| `hide_cursor_time`               | `5000`  | ms before hiding cursor.                |
| `auto_play_media`                | `null`  | `null` / `true` / `false`.              |
| `preload_iframes`                | `null`  |                                         |
| `post_message`                   | `true`  |                                         |
| `post_message_events`            | `false` |                                         |
| `focus_body_on_page_visibility_change` | `true` |                                  |

### Appearance

| Key                  | Default                                                  | Notes                                                                   |
|----------------------|----------------------------------------------------------|-------------------------------------------------------------------------|
| `background_color`   | `black`                                                  | CSS color.                                                              |
| `background_size`    | `contain`                                                | `contain` / `cover`.                                                    |
| `reveal_version`     | `6.0.1`                                                  | RevealJS version interpolated into the CDN URL.                          |
| `reveal_theme`       | `black`                                                  | `black` / `white` / `league` / `beige` / `sky` / `night` / `serif` / `simple` / `solarized` / `blood` / `moon` / `black-contrast` / `white-contrast` / `dracula`. |
| `cdn_url`            | `https://cdn.jsdelivr.net/npm/reveal.js@{reveal_version}` | Override to use Cloudflare or unpkg.                                    |
| `title`              | `Manim Slides`                                           | `<title>` element.                                                      |
| `assets_dir`         | `{basename}_assets`                                      | Directory next to the HTML where videos are written (without `--one-file`). |

### PDF print

(Used when the deck is printed via the browser's "Print → Save as PDF" workflow.)

| Key                          | Default                        | Notes                                       |
|------------------------------|--------------------------------|---------------------------------------------|
| `pdf_max_pages_per_slide`    | `Number.POSITIVE_INFINITY`     | Cap pages per slide.                        |
| `pdf_separate_fragments`     | `true`                         | Separate page per fragment.                 |
| `pdf_page_height_offset`     | `-1`                           | px adjustment.                              |

### Export-related (Manim Slides specific)

| Key             | Default | Notes                                                                      |
|-----------------|---------|----------------------------------------------------------------------------|
| `one_file`      | `false` | Inline videos as data URIs. Same as `--one-file`.                          |
| `offline`       | `false` | Download CDN JS/CSS into the assets folder. Combine with `one_file` to inline. |

## Single-file vs separate-assets output

```bash
# Default: HTML + <output>_assets/ next to it. Don't move the HTML alone.
manim-slides convert MyScene out.html

# Single-file: videos are inlined as base64 data URIs (very large file).
manim-slides convert MyScene out.html --one-file

# Fully offline: also bundle RevealJS itself.
manim-slides convert MyScene out.html --one-file --offline
```

## Custom Jinja2 templates

Pass `--use-template path/to/template.html`. The default template is at `manim_slides/templates/revealjs.html` in the installed package — fetch it with `--show-template`:

```bash
manim-slides convert --to=html --show-template > my_template.html
```

Then edit `my_template.html` to add RevealJS plugins. The default template only enables `notes` and `markdown`. To add `highlight` and `math`:

1. Add `<script>` tags in the template:

   ```html
   <script src="https://cdn.jsdelivr.net/npm/reveal.js@{{ reveal_version }}/plugin/highlight/highlight.js"></script>
   <script src="https://cdn.jsdelivr.net/npm/reveal.js@{{ reveal_version }}/plugin/math/math.js"></script>
   ```

2. Register the plugins in the `Reveal.initialize({ plugins: [...] })` block:

   ```js
   plugins: [ RevealNotes, RevealMarkdown, RevealHighlight, RevealMath.KaTeX ]
   ```

3. Add the highlight CSS:

   ```html
   <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@{{ reveal_version }}/plugin/highlight/monokai.css">
   ```

> **Caveat:** `PresentationConfig` and other Pydantic models exposed inside the template are NOT public API. They may break across releases. Pin `manim-slides` strictly when relying on a custom template.

## Sharing the deck

- For email / one-shot share: `--one-file --offline` produces a fully portable single HTML.
- For GitHub Pages: see the [`manim-slides-starter`](https://github.com/jeertmans/manim-slides-starter) repo (GitHub Actions render + auto-publish).
