# Animated collage production notes

## Make the visual story legible

Use the original series' full-frame cutaways as the model. In *Unspoken Baatein*, the letter and envelope give silence a physical form, a family image grounds the parent–child passage, and the envelope returns for “Shuruaat kijiye.” A fully animated reel needs that same continuity across its quiet beats. Leave one composition on screen long enough to become familiar, then let a fold, occlusion, illustrated line, or change in the relationship between objects carry the next thought. Mix still plates, low-rate stop-motion accents on individual layers, and occasional smooth moves. Preserve the delivery cadence when a paper layer holds for several frames.

Give the narrator a point of view and use examples with objects people can recognize. Use one dominant subject per beat and keep texture contrast below the contrast of text and cutouts. Try uncoated paper, newsprint grain, fabric weave, ink bleed, or a photographed paper edge where the material helps. Give most frames a stable area of negative space. Save busy entrances and larger scale changes for turns in the argument. Choose visual metaphors, textures, and a palette fresh to the topic.

### Cue-sheet example

Topic → Why a long to-do list feels exhausting. Hook → “Kabhi list itni lambi hoti hai ke shuru karna hi mushkil lagta hai?” Payoff → “Bas pehla kaam chun lo.” This is a sample beat sequence. Re-time it to the recorded words and leave room for the rest of the argument in a longer reel.

| Reel time | Narration cue | Composition and motion | Selective type and sound |
| --- | --- | --- | --- |
| 0.00–3.80 | “Kabhi list itni lambi…” | Start on a folded list already in frame. Unfold it down the page on “lambi.” | “itni lambi” becomes legible on the line. Use one quiet paper flap. |
| 3.80–7.20 | “…ke shuru karna hi mushkil lagta hai?” | The strip spills into a stack and covers a pencil. Hold through the question. | Give the picture space. Let the bed duck under the question. |
| 7.20–10.80 | “Bas pehla kaam chun lo.” | Pull out the top strip to uncover the pencil. Draw a single check after “chun lo.” | “pehla kaam” lands with the voice. Add a short pencil scratch on contact. |
| 10.80–12.10 | Closing hold | Keep the checked strip and settle the layers into a quieter composition. | Bold Kalam “Pehla kaam.” Let the bed fade. |

Keep one editable cue sheet with start and end time, spoken line or audio marker, scene action, on-screen words, assets, and sound cue. Use output time throughout. For a code-based renderer, seek each composition deterministically from the same clock and keep editable text and animation timings separate from raster assets.

## Build with offline-ready assets

- Search for the actual object, illustration, or material. Try museum open-access collections for prints and illustrations, public archives for photographs, and texture libraries for scans. Verify the individual item and its terms at the original source. Search thumbnails and a collection's landing page alone give too little information about an individual asset. Check permission to crop, mask, recolor, and include the source file in the editable handoff. If a useful file cannot be packaged on suitable terms, use an original or suitably licensed substitute.
- Put the used assets in the project before rendering. Keep the original where useful and permissible, and save transparent cutouts as editable layers. In the manifest, record filename, title and creator, source item URL, licence or terms URL, alterations, and any required credit. Label generated assets as generated and illustrated reconstructions as illustrations where the distinction matters. Include font notices and a ready-to-copy credit for music that requires one.
- Use the project's existing renderer for revisions. For a new project, use HyperFrames when available and appropriate for layered timeline work. Follow its skill for authoring and validation. A deterministic Pillow compositor with FFmpeg is a workable local route on this series, especially when the existing collage tools are available. The companion `collage-reel-editing` skill has an optional `assets/reel-kit` directory with paper primitives and Cormorant Garamond, Barlow Condensed, and Kalam. Copy `paper.py` with its adjacent `assets` folder and licence notices when reusing it. The kit uses Pillow, NumPy, and OpenCV. The workflow also works with original paper layers and locally packaged fonts. Store timing, scene layers, captions, and audio so a revision can be made from source.

## Voice, mix, and delivery checks

- Check a sample with a bilingual phrase before committing to a narrator. For synthesis, a pronunciation-friendly input can differ from the public caption spelling. Keep the displayed Roman Urdu natural and faithful to the final wording. Verify captions against the recorded voice and word timings. If synthesis cannot handle a critical line, try another available voice or rewrite an original line with the same meaning and re-time it. Preserve supplied quotations and scripts unless the user authorizes edits.
- Keep narration, music, and Foley as separate 48 kHz WAV stems where practical. Begin with the bed roughly 14–16 dB below voice by RMS during active narration, then listen and tune. A brief low opening accent works when it leaves room for the first syllable. Aim near −14 LUFS integrated and around −1.5 dBTP as working targets. Measure the encoded AAC. Check quieter phrases and watch for music swells or paper sounds masking consonants.
- Preview consecutive frames around entrances, folds, captions, and the final handoff to the outro. At phone size, verify that vertical platform controls have clearance, especially along the right and bottom edges. Decode the encoded file, probe dimensions, cadence, audio, and duration, and check continuity and the final frame. Use timecoded stills from the actual master for the contact sheet. For a listening check, play the encoded file when playback is available and report any check that could only be measured.
- Version the MP4 and keep the handoff reproducible with a relative-path project, used assets, stems, and a short render command or project-opening note. Include the final script and cue sheet, and carry the asset credits into the project. For a music-only revision, compare the video stream against the approved master when retaining it. The companion skill has a PyAV verification helper at `scripts/verify_reel.py` if available.
