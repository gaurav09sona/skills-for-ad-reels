# Examples and Focused Revisions

Adapted from the upstream skill's concise scene, dialogue, and troubleshooting examples. All prompt direction is English, including when the user briefs in another language. Non-English quoted dialogue and exact visual copy are intentional content exceptions. These are teaching prompts, not generated or benchmarked Kling results. Asset IDs are illustrative unless a real mapping has been confirmed.

## 4.5 Preview with paired frames — 12 seconds

The opening shows a folded desk lamp. The ending shows the same lamp upright and lit. Both images show the same desk from the same angle, without hands. Assign the folded view to the first frame and the lit view to the last frame in the interface.

~~~text
Start in the supplied opening composition. Keep the camera locked and the lamp base planted on the desk throughout one continuous take.
0–3 seconds: A hand enters from the right and grips the rim of the folded shade.
3–8 seconds: The hand raises the shade in a smooth arc. The two hinged arms unfold, bringing the shade to its final height and angle.
8–12 seconds: The hand releases the shade, taps the switch on the base and leaves to the right. A warm pool of light settles across the desk. Hold the supplied ending composition.
~~~

If the second image is a separate product design reference, this pair no longer describes the brief. Consider 4.0 Omni for that role.

## 4.5 Preview from text — 40 seconds

The brief requests a vertical short with a Korean closing line. Keep the 9:16 setting outside the prompt. The cuts belong to a single video.

~~~text
0–6 seconds: A close view of a potter's thumb pressing a shallow notch into the rim of a spinning clay cup. The wheel slows to a stop.
6–18 seconds: Cut wider. The potter slides a wire under the cup and lifts it onto a wooden board. Follow the cup sideways until it rests beside the window.
18–30 seconds: Cut forward in time to the same window. The finished cup now has a pale blue glaze. Push in slowly as the potter pours tea, keeping the notch visible on the near rim.
30–40 seconds: Cut to a steady medium view. The potter turns the cup toward her guest, smiles and says quietly in Korean, "이제 네 거야." The guest takes it with both hands. Hold on the empty board as the cup leaves the frame.
~~~

If the 40-second brief also requires an uploaded voice, explain that 4.5 cannot take it and 4.0 cannot cover 40 seconds in one clip. Offer text-directed speech for the full sequence or a revised 4.0 plan with the voice reference and shorter clips.

## Animate a photo — 5 seconds

Brief: the person in a bus-stop photo notices someone approaching; keep the camera fixed.

~~~text
Use the supplied photo as the first frame. The person looks toward frame-right, then turns their head slightly in that direction. Their shoulders relax and a small smile appears. Preserve the face, hair, clothing, and bus-stop layout from the photo. The camera stays fixed at eye level. A passing bus is audible in the distance. No background music or subtitles.
~~~

## A deliberately short idea

~~~text
A paper boat drifts slowly across a shallow puddle. A fixed camera at water level watches it pass, leaving small ripples behind it.
~~~

A short prompt does not automatically need timeline, equipment, music, or subtitle sections.

## English direction with Korean dialogue — 10 seconds

Brief: preserve Jisu's and Minho's exact Korean lines; no subtitles.

~~~text
A quiet bicycle repair shop after closing. Jisu stands beside a bicycle on a work stand; Minho sits at the wooden bench. Hold one medium two-shot with a fixed camera. Warm light from the desk lamp falls across the tools.
Jisu glances at the bicycle, looks at Minho, and asks softly in Korean, "아직 기억해?" After a brief pause, Minho looks up and replies in Korean, "당연하지." Jisu rests her hand on the saddle and smiles. Keep their positions and clothes consistent.
Audio: distinct natural voices, subtle room tone, and a low desk-fan hum. No background music or subtitles.
~~~

The brief may be Korean, but all directing prose stays English. Do not translate the requested Korean dialogue unless the user asks to change the spoken language.

## Preserve requested music and subtitles — 8 seconds

Brief: a warm tea advertisement, gentle piano, and the exact Korean subtitle "잠깐의 여유" during the final three seconds.

~~~text
A white teacup rests on a wooden table beside a window. Soft morning light enters from the right, illuminating the rim and thin wisps of steam. In one continuous shot, the camera slowly moves closer and holds a composition that includes the cup's handle during the final three seconds.
From 5–8 seconds, display the exact Korean subtitle "잠깐의 여유" at the bottom center, comfortably inside the frame edges. Use one line of readable white lettering with a subtle dark shadow, maintaining a stable size and position.
Audio: gentle piano and subtle room ambience. No dialogue.
~~~

Do not append "No music or subtitles" when either is requested.

## Unsupported settings

Brief: Flash, 30 seconds, 4K, and first-and-last frames.

Explain that these requirements conflict with Flash's documented limits. To preserve 30 seconds, 4K, and first-and-last frames, propose the full 4.0 model after checking the selected interface. To retain Flash, propose redesigning within its documented maximum of 20 seconds and 720p, without silently discarding important timing, quality, or keyframe requirements. A conditional draft is possible, but must not be presented as a supported final configuration.

## Troubleshooting

| Result | First revision to try |
| --- | --- |
| Camera circles the product | Separate a fixed viewpoint from the product's own rotation |
| Photo appearance changes | Remove invented appearance details; specify movement and preserved attributes |
| Extra people appear | Identify the people in the shot and what each one does |
| References blend backgrounds or clothing | Narrow each asset's contribution and specify attribute priority |
| Sequence feels rushed | Offer fewer actions or more time |
| Wrong person speaks | Connect names, screen positions, turn-taking, and exact lines |
| An edit changes the whole room | Narrow the edit and specify the retained spatial layout |
| Music masks dialogue | Specify the sound balance and dialogue priority; exclude unwanted music |
| Text or subtitles are incorrect | Simplify exact copy, placement, and display intervals; suggest finishing in an editor when needed |
| Final direction follows the brief's non-English language | Translate direction into English while preserving intentional quoted speech and exact visual copy |

Change the part most closely related to the failure first. Do not replace the whole prompt with a long prohibition list.
