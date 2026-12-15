# Brand kits

Every project is scaffolded against one brand kit: `python tools/new_project.py ... --brand <name>`. The kit's colours, fonts, logos and rules are copied into the project, so a finished project keeps rendering the same even if the kit changes later.

`example/` is a neutral placeholder kit. It renders out of the box, but it is not a real brand. Make your own before you ship anything.

## Make your own kit

1. Copy `brands/example/` to `brands/<your-brand>/`. The folder name is the `--brand` value: lowercase letters, digits, `-` and `_`.
2. Edit `tokens.json` (format below).
3. Put your font files in `fonts/` and your logo files in `logos/`, or point `logos` at absolute paths elsewhere.
4. Rewrite `brand.md`: what each colour, face and logo is for, plus your brand's rules. The agent reads it before every piece.
5. Test it: `python tools/new_project.py --dir <a temp folder> --slug kit-test --title "Kit test" --brand <your-brand> --type loop`. The scaffold validates the kit and stops with a clear message if anything is wrong.

For a client or a one-off brand, put the kit in `brands/clients/<name>/` instead. Intake can capture one there.

## tokens.json

| Key | What it holds |
|---|---|
| `name` | Display name, for example "Grace Hill Church". |
| `colors` | `{name: "#RRGGBB"}`. Must include `bg`, `text` and `accent`. Each becomes the CSS variable `--c-<name>`. The recipes also use `bg2`, `ink` and `warm_white` when they exist and fall back to built-in values when they don't. |
| `fonts` | A list of `{role, family, file, weight, style, note}`. `file` is a plain file name inside `fonts/` (.ttf, .otf, .woff or .woff2). `weight` is `"400"` or a variable range such as `"100 900"`. `style` is `normal` or `italic`. Roles `display` and `body` are required, and each role becomes `--f-<role>`. One entry per file. |
| `logos` | `{key: path}`, relative to the kit folder or absolute. The starter scene looks for `full_color_on_dark`, then `full_white`, then the first logo it finds. |
| `rules` | A list of short house rules for this brand. |

## Fonts

The engine renders with the font files in the kit, never with whatever happens to be installed, so every frame looks the same on every machine. That means the kit has to contain the files.

- Only bundle fonts you have a licence to use and redistribute. SIL Open Font License fonts (most of Google Fonts) are fine; keep their licence text next to them, as `example/fonts/OFL.txt` does.
- Don't copy system fonts (the ones that ship with Windows or macOS) into a kit you share. Their licences usually allow local use only.
- Commercial fonts: check your licence covers video and redistribution before you commit them to a shared repo.

## Logos

- Use the real files. PNG with transparency or SVG both work.
- Keep a version for dark backgrounds and one for light, plus one-colour versions if you have them.
- `tools/logo_vectors.py` traces a PNG logo into shapes when a piece needs the parts of the mark to move separately.

## Rules

Write down the rules your designer would enforce: how the name is written, logo clear space and minimum size, which colours may touch, banned words, claims you may and may not make. Put the short form in `tokens.json` `rules` and the reasoning in `brand.md`.
