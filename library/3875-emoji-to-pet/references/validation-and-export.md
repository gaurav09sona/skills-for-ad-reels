# Validation and export

Use the target manifest as the source of row/frame geometry. Check it against actual image pixels and frame files, rather than editing a count until tests pass. A format/version claim requires matching metadata and assets. Do not upgrade a legacy sample just because an installed skill defaults to v2; disclose incompatible tooling and choose the appropriate existing-asset mode.

Processing requires an actual tool capable of the input layout. Generated strips may have uneven spacing and need component extraction or reviewed row-stable cropping; equally dividing the canvas is not universally valid. Avoid per-frame fit-to-cell resizing that introduces scale popping. Preserve original images and write processed results to a new directory. Do not draw new poses or silently invent missing states.

Minimum asset checks:
- actual dimensions, cell dimensions, ordered row count, used and unused cell occupancy;
- transparent background and no hidden RGB residue; edge pixels/cropping and accidental body holes;
- same identity/palette, foot or anchor stability, size changes and whole-body coverage;
- state semantics, direction, frame order, loop boundary and state transitions.

Bounding-box bottoms are only a proxy for feet. Jumps legitimately move vertically; compare movement semantics before normalizing them. Geometry success is not evidence that motion looks natural. Record static AI observations separately from dated human motion review.

Preview requirements: correct aspect ratio and per-row timing; pause and step controls; reduced-motion support; keyboard and mobile layout if web-based. Manual controls must not pretend to read Codex task state. A public preview must not automatically connect to localhost or expose a local relay. A text-prompt generator must not imply it generated new pet imagery.

Export only the active runtime metadata, approved atlas, applicable notices and a concise validation summary appropriate to the target. Use an explicit file allowlist. Verify archive member paths are relative, with no traversal, logs, credentials, private absolute paths, complete run data or unlicensed references. Keep full diagnostics outside public packages. Do not grant a blanket license over third-party art or copied tools.

A legacy installation candidate is not a verified current-Codex installation. Without authorized runtime testing, say that compatibility remains unverified. An unfinished or visually failed result may be delivered as a clearly labeled diagnostic preview, not a passed pet package. Publishing and replacing installed assets remain separate actions requiring authorization.
