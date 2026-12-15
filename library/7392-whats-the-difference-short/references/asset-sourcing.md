# Asset sourcing

## Source modes

- `generated`: Prefer original, redistributable scene images from an available image-generation tool.
- `provided`: Use files supplied by the user and preserve their filenames in the source record.
- `web`: Download only when the user asks for real or trending references and web access is available.
- `placeholder`: Create the package and leave explicit image requirements when final assets are unavailable.

## Web assets

1. Prefer official press kits, Wikimedia Commons, government sources, or clearly licensed stock media.
2. Record the direct page URL, creator or owner, access date, and known license or usage note.
3. Save the unmodified download under `assets/reference/`; save the finished generated scene under `images/`.
4. Do not claim that search-engine visibility grants reuse rights.
5. Do not commit downloaded movie stills, anime frames, celebrity photos, or trademarks to this public skill repository.

## `SOURCES.md` entry

```markdown
## Asset or definition name

- Source: https://example.com/direct-page
- Publisher/creator: Name
- Accessed: YYYY-MM-DD
- Usage note: License, press-use note, user-provided status, or unresolved rights warning
- Used in: scene-01.png
```
