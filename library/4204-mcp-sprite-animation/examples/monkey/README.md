# Angry monkey example

A cute, angry monkey in an anime-influenced pixel-art style, walking in place to the right.

## Included assets

- `reference.png`: original transparent character reference.
- `angry-monkey-walk-6s.mp4`: source motion clip (about 6.08 seconds at 24 FPS).
- `transparent-sheet-native.png`: background-removed 4×3 grid, 768×768 cells.
- `walk-right-sheet.png`: 4×3 atlas, 128×128 cells, with real alpha.
- `walk-right.json`: source indices, per-pose timing, atlas rectangles, and shared origin.
- `preview.gif`: checkerboard viewing preview.
- `sprite-pack.zip`: individual native/128×128 PNG frames, atlases, JSON, and previews.

## Provenance and observed quality

The reference was generated using an OpenAI image tool. The initial source video was generated in Magnific's web interface using MiniMax H3 Max Turbo while the MCP connection was being established. It was then retrieved, analyzed, and retimed through direct Magnific MCP requests. The transparent pose sheet was uploaded and background-removed through MCP. Local FFmpeg/Pillow scripts selected and packaged the frames.

The published skill explicitly uses MCP for future remote operations; it does not reproduce the initial browser workaround or bundle its authentication adapter.

The selected source frames are 26, 28, 30, 32, 35, 37, 39, 41, 44, 46, 48, and 50, with frame 52 as the exclusive end. This covers both alternating steps inside the clip and avoids its original endpoint mismatch. The shared origin (76, 113) is a manual estimate in the 128×128 output cell.

All 12 exported poses have real alpha, consistent cell dimensions, and visible feet/tail. The source contains some shape/tail variation; this is a prototype extraction, not hand-cleaned pixel animation. It has not been integrated into a game engine.

See the root README for an offline reproduction using the general helper. No account identifiers, live credentials, signed download links, or private run logs are included.
