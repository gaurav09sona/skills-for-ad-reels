# Source Rights and Independent Research

Use this gate before downloading, clipping, rendering, or delivering any third-party visual or audio. Canonical accuracy and permission to use a source are separate questions: a source may prove the scene while still being unusable in the edit.

## Independence boundary

Build the source library from the supplied voiceover and fresh research. Do not inspect, copy, import, or adapt Claude/Fable/competing-agent source lists, downloads, timestamps, clip folders, scene maps, code, or renders. Keep this run in a uniquely named project directory. Only compare against competing work when the user explicitly requests that comparison in the current request.

## Source priority

Prefer, in order:

1. Footage and audio created or captured by the user, with the user's confirmation that it may be edited.
2. Original captures made for this project from legitimately accessed media, subject to the relevant game/platform terms.
3. Publisher/developer-provided media whose stated terms permit the intended reuse.
4. Explicitly licensed stock, Creative Commons, or public-domain material with all conditions satisfied.
5. Other third-party material only when written permission or a clearly applicable licence is recorded.

“Official,” publicly viewable, downloadable, credited, transformed, short, or already on YouTube does not by itself grant reuse rights. Do not bypass DRM, authentication, paywalls, download controls, or platform restrictions. Do not treat fair use/fair dealing as guaranteed clearance.

## Research the canonical scene

For each spoken claim:

1. Resolve canonical character, boss, weapon, ability, location, encounter, phase, and game/version names.
2. Search primary publisher/developer pages, in-game footage, official guides, or direct captures first. Community guides and wikis may supply search terms, but verify the final identification against the game or an authoritative primary source.
3. Record fact-research URLs separately from media-source URLs.
4. Inspect the media itself using the hierarchical contact-sheet workflow in `semantic-scene-mapping.md`.
5. Confirm the exact entity and action in motion, not from a filename, title, thumbnail, description, or comment.

## Rights manifest

Create `work/source_manifest.json` before making derived clips. Keep proof such as licence text, permission messages, receipts, or terms snapshots under `work/rights/`.

```json
{
  "sources": [
    {
      "sourceId": "source-001",
      "localPath": "sources/source-001.mp4",
      "sha256": "full-file-hash",
      "originUrl": "https://authorized-origin.example/item",
      "ownerOrPublisher": "Recorded owner name",
      "sourceType": "user-provided|own-capture|publisher-media|licensed-stock|cc|public-domain|third-party",
      "acquiredAt": "ISO-8601 timestamp",
      "acquisitionMethod": "User transfer, own capture, or permitted download method",
      "authorizationBasis": "Specific user statement, permission, licence, or terms clause",
      "licenseName": "Licence name/version or none",
      "licenseUrl": "URL to exact terms",
      "requiredAttribution": "Exact text or none",
      "usageRestrictions": ["Recorded restrictions"],
      "approvedForDerivativeEdit": true,
      "commercialUseAllowed": "yes|no|unknown",
      "claimRisk": "low|medium|high|unknown",
      "rightsStatus": "cleared|conditional|blocked|unknown",
      "canonicalSceneNotes": "What encounter/version this source actually shows",
      "notes": "Any assumptions that require user review"
    }
  ]
}
```

Use real values; the example URL and identifiers are placeholders. For every derived clip, record `parentSourceId`, source in/out times, transformations, output hash, and inherited rights conditions. Register voiceover, music, and sound effects as separate sources even when the user supplied them.

## Acquisition and integrity workflow

1. Confirm the source's origin and exact rights basis before acquisition.
2. Obtain it only through an authorized transfer, capture, API, or download method.
3. Save the original unchanged under `sources/originals/`; derive trims and transcodes elsewhere.
4. Compute SHA-256, probe duration/codec/resolution/audio, and add the manifest entry.
5. Quarantine sources with `unknown` or `blocked` rights status; they may inform research but cannot enter the render pipeline.
6. Carry attribution and other licence obligations into the delivery metadata/checklist.

Never crop, zoom, mask, blur, or cover a watermark to conceal provenance or evade attribution. Cropping is allowed only for composition after rights are cleared and required marks remain compliant. Removing a watermark does not create permission, and transformative editing does not cure missing rights.

## Release gates

A source may enter `semantic_visual_map.json` only when:

- Its file hash matches the manifest.
- `rightsStatus` is `cleared`, or `conditional` with every recorded condition implemented.
- `approvedForDerivativeEdit` is true.
- The exact selected interval has been visually inspected.
- Required attribution and usage restrictions are represented in the handoff checklist.

Before delivery:

- Verify that every `sourceId` used by the visual map exists in the manifest and no quarantined source leaked into cached or precomposed media.
- Recheck licence obligations for music, sound effects, fonts, and voiceover as well as gameplay.
- Report remaining claim risk honestly. Clearance lowers risk but cannot promise that an automated platform claim will never occur.
- Provide the source manifest and attribution text with the final file. Keep upload/publishing under user control unless the user separately authorizes it.

## Failure rules

- Missing origin, licence, permission, or file hash means `rightsStatus: "unknown"`; do not render that source.
- Conflicting licence terms mean `rightsStatus: "blocked"` until resolved.
- A user-provided file may be recorded as user-authorized for editing, but note that the user authorization does not prove ownership of embedded third-party media.
- If an exact semantic match exists only in uncleared footage, do not substitute a wrong but cleared scene and do not use the uncleared scene. Report the precise blocker and the safest acquisition options.
- If attribution cannot fit or be delivered as required, the source is unusable.
- Never fabricate permission, ownership, licence terms, canonical identity, or research evidence.
