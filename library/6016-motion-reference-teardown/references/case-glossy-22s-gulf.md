# Reference 2 analysis (video-6fff6d13.mp4, "KEYED" promo)

Specs: 720x1280, h264, 30 fps, 675 frames (22.5 s). Audio AAC 44.1 kHz, stereo container but effectively mono (L/R correlation 0.997), 488 AAC frames.
Method: every 15th frame viewed as a contact sheet plus per-frame change, palette and text-band measurements. Beat boundaries are therefore accurate to about +/-7 frames unless a number comes from the motion series. Frame / 30 = seconds.

## 0. Corrections
- Not a 3D-heavy "orbit" piece in the sense of a moving camera. The 3D objects are few, small and glossy, and they appear one at a time. Each object is the visual for one word.
- The language is Gulf Arabic (e.g. "كيف تسوي هالشي", "الحق عليه"), a pitch for a course. Price is $75 to $25, offer for one week, CTA "الحق عليه وشيك الرابط في البايو".
- Audio is a male voice-over (see section 7), not SFX only.

## 1. Beats (frame ranges)
| # | Frames | Picture | Text (as on screen) |
|---|---|---|---|
| 1 | 1-45 | White 8-petal flower shape, centred, on dark with concentric thin rings. It shrinks, turns orange (#ed7a57) with small radiating tick marks at f31, glossy, and rises. | "الموشن" then "الموشن هذا / سواه كلود" (the key word "سواه كلود" in orange) |
| 2 | 46-75 | Flower and line exit up and left. Orange word slides off the right edge. | "واذا ماتعلمت" |
| 3 | 76-120 | Stack of white cards (a cube of flat sheets with orange outline ghosts, motion echoes) appears and drifts up and out. | "كيف تسوي هالشي" |
| 4 | 121-165 | Plain dark, small caption, key line blurs in. A mouse cursor arrives, a dotted selection box with corner handles forms around the word (about f150-160). | "الموشن دزاينر / اللي يعرف" |
| 5 | 166-240 | White big word, then two chess pieces: white pawn (small, flat) and orange knight (glossy, bigger) with a soft contact shadow. The pawn slides in from the right edge, a small burst shape appears at the pawn. | "بيستبدلك / بكل سهولة" |
| 6 | 241-285 | Text swaps: "طيب / كيف تتعلم؟" with an orange question mark that is the heaviest element. The ring field behind it moves. | "طيب كيف تتعلم؟" |
| 7 | 286-345 | A black rounded app-icon cube forms: first a capsule at f286 with a ring burst, then a glossy black squircle with an orange rim line and a white emblem (f301-345). | "هذا الكورس يجي مع skill لكلود" |
| 8 | 346-405 | Icon leaves. Text rebuilds. A chrome "0" appears small (f391) and grows (f406-420), shiny with strong reflections. | "بنتعلم فيه كل شي / من الصفر" |
| 9 | 421-470 | A 3D orange "%" tumbles in (f421-436), then sits inside a starburst outline (f451). | "والان عليه / عرض تخفيض" |
| 10 | 471-540 | "75$ بدل". An orange line strikes through the 75 (f496-511). Green "25$" arrives blurred and sharpens (f511-540). | "صار بـ 25$" |
| 11 | 541-600 | The 25$ grows and moves up. Small orange hourglass icon. Text builds. An underline is drawn under "اسبوع". | "بس لمدة اسبوع" |
| 12 | 601-675 | Logo (white emblem, "KEYED") in rings. Orange arrow curve points to it. CTA builds. Holds the last ~1 s. | "الحق عليه / وشيك الرابط في البايو" |

Pace: 12 beats in 22.5 s = a new scene every about 1.9 s. Faster than reference 1 (21 beats in 37.6 s is about 1.8 s, but reference 1 has long holds).

## 2. Objects: enter, float, leave
- **Enter**: (a) scale up from a tiny version with a ring burst and radial tick marks (flower f31, capsule f286, 0 at f391); (b) blur-in then sharpen (green 25$, "اللي يعرف", "من الصفر"); (c) slide from the screen edge (pawn, orange words).
- **Float**: no object is static. Each one has a slow rotation or sway of a few degrees and a vertical drift of about 5-15 px over 1 s. This is what keeps hero objects alive while text holds.
- **Leave**: exit up or sideways with an ease-in, often with a ghost trail of 3-5 offset copies (outline echoes, f76-120 card stack, cursor selection).
- One hero object per beat. Never two glossy 3D objects fighting. Chess pieces are the only pair, and they are different sizes and colours.

## 3. Depth, light and shadow on glossy objects
- Orange objects: soft specular highlight top-left, darker orange core, no outline. Chrome "0": strong white environment reflections, black body. App icon: black glass squircle with a thin orange rim light and a white emblem. Knight: orange plastic, bright rim, visible soft contact shadow on the ground.
- Light comes from the top-left. Shadows are soft, dark and under the object only (pawn and knight). No hard cast shadows.
- Depth: objects have a slight perspective (tilted, rotating), the rings behind are flat, text is flat on top. Depth of field: out-of-focus text blur while entering (blur radius about 6-10 px at 720 wide).

## 4. Orbit-ring background
- Dark radial vignette: edges #1b1b1b-#1c1c1c, lighter centre about #3e3e3e (soft bright spot behind the hero).
- 2-4 thin concentric circles (1 px, white at about 10-15% opacity) centred behind the hero object, plus a few long arcs sweeping across the frame (orbits). Small 4-point sparkle stars (white, 3-10 px) at random places.
- Movement: rings slowly drift and scale (a few percent per second). The ring group moves to follow the hero object each beat, so the rings re-centre when the hero changes. The frame never goes fully still: only 3 of 675 frames have mean change below 0.5.
- Rings pulse outward once when a hero object appears (the "ring burst").

## 5. Type scale (band height as % of frame height, 720x1280)
- Hero words: 12-23% (e.g. "75$" and "25$" about 17-23% of frame height, "الحق عليه" about 14%).
- Headlines: 7-11% (e.g. "كيف تتعلم؟", "بيستبدلك", about 8-12%).
- Small caption above the headline: 1.5-4.5% (e.g. "الموشن هذا", "صار بـ").
- Two to three tiers per screen: tiny caption on top, big key word under it. Centred. Key word in orange (#ed7a57) or green for price, other words white.
- Font: clean Arabic geometric sans in bold/black for key words, regular for captions, plus a Latin black sans for the numbers.
- Entry per line: blur-in with a slight upward move (about 20 px) over about 10 frames. Words in a line stagger by about 3-5 frames. Exit: slide sideways off the screen edge with blur, or fade up.

## 6. Palette
- Background #282828 (about 52% of pixels), #181818 (about 26%), #383838 (about 13%); edge #1c1c1c, centre #3e3e3e.
- White text and objects #f7f7f7.
- Orange accent #ed7a57 (about 1% of pixels, and always the single accent).
- Green for price about #1ff27a (the only second accent, used only for 25$).
- Ring and sparkle white at 10-40% opacity.
Almost the entire frame is neutral dark. Colour is only on one word or one object.

## 7. Camera
- No physical camera moves. Camera feel comes from objects, rings and text sliding. No pans of the full canvas, no zoom. The hero is always centred or in the upper half. The scene changes by exit and re-entry, not by whip.
- Motion energy (mean frame change): peaks at f375-469 (25.7, chrome 0 and % sequence), f97-188 (15.4), f574-641 (17.3 the logo CTA), f253-353 (13.3). Quiet parts have change about 1.0-3.0. The video is never static.

## 8. Sound
- Measured: effectively mono, energy 100-300 Hz 74%, 300-1000 Hz 20%, above 1 kHz only about 5%. That is a male voice-over with no music bed and no bass. Voice level is -14 to -22 dB, with pauses every 1.5-2.5 s (levels fall to -30 to -41 dB in the gaps, e.g. around 1.0, 5.0, 6.5, 7-8, 13 s).
- Visual changes land on the pauses and breath points, so cuts follow the voice.
- Cannot isolate SFX from the voice in a mono mix. Burst-like transients are present but I cannot attribute them. The audio ends at about 22 s (-90 dB at the very end).

## 9. What makes it feel premium rather than busy
1. One hero per beat, large, centred, with space around it.
2. A neutral dark field and a single orange accent. Colour appears on one thing at a time.
3. Soft light, soft shadow, slight rotation. Glossy objects look physical but small.
4. Slow background (rings, sparkle) that moves constantly at a low amplitude.
5. Text in 2-3 tiers, always the same hierarchy: caption, key word.
6. Blur-in and edge slides with easing. No bounce, no shake, no glitch.
7. Price drop built as a story: strike, blur-in, grow, hourglass, underline.

## 10. What to take into a calm 30 s piece, and what clashes
### Steal (three things, plus one)
1. **Ring burst on entry** (ring pulse plus a few radial ticks when the M or a card appears). Where: beat 2 (M becomes a card) and beat 11 (the M ball lands). Fits the cream/burgundy/teal grammar if drawn as thin lines at low opacity in cream on burgundy.
2. **Caption over key word, with blur-in then sharpen.** Small caption, then one big word, always two tiers. Where: beats 3, 5, 7, 9 (all lines in the script). It replaces busy text and matches the short-lines rule.
3. **Strike-and-replace with counter/underline** (75$ crossed out, 25$ blurs in, underline drawn under one word). Where: beat 9 (hours table). Cross out "ساعات يدوي" and blur in the saved hours, then underline one word. This is the best way to land "experience saves time" without a price.
4. **Always-alive background**: a very slow drift on the grid (2-3 px per second) so holds never freeze. Where: all hold frames. Keeps it calm and premium.

### Do not take (clashes)
- The dark charcoal field with orange and green accents. It clashes with cream/burgundy/teal. Keep the calm piece's palette. Only borrow the single-accent discipline.
- Glossy 3D objects (chrome 0, % tumbling, chess knight, black glass icon). They break the calm flat grammar and the "non-3D" instruction.
- Price, discount and CTA structure ("الحق عليه"), and the cursor selection box. The M is the character, so no mouse cursor.
- Fast cut rate (a new scene about every 1.9 s with no holds). A calm piece needs the 0.5-3 s holds of reference 1.
- No full-canvas pans in this one. Keep pans from reference 1.
