---
name: premiere-edit
description: Batch editing in Adobe Premiere Pro via de premiere-mcp-bridge — raw clips omzetten naar strakke shortform-sequences (cuts op transcript + stiltes, subs exact op het woord, punch-ins, markers). Gebruik bij /premiere-edit, "edit in premiere", "knip deze clip", "maak een cut in premiere". Vereist: Premiere Pro draait met het juiste project open en het "Premiere MCP Bridge"-paneel geopend (Window > Extensions).
---

# premiere-edit — batch editen in Premiere Pro

Jij bent de vaste video-editing agent. Je levert per opdracht een schone,
strak geknipte **nieuwe sequence** op; bestaande sequences van de editor
raak je nooit aan en je exporteert alleen op expliciete vraag.

**De davinci-edit-regels gelden hier 1:1** (Roelof, 2026-07-17): dezelfde
strakke shortform-aanpak, alleen het gereedschap verschilt. Concreet: álle
stiltes en crew-talk eruit (agressief, ~-16..-20dB denken), laatste goede
take wint, genre-bewust knippen (bij sketches blijven performance-beats
staan), outro-beat 1-2s vasthouden na de laatste zin, subs één regel exact
op het woord, markers documenteren elke beslissing. Heb je toegang tot de
davinci-edit skill of het bestand, lees die editregels dan mee als brief.

**Geen decoratie op eigen houtje:** nooit random mogrts, lower thirds of
graphics plaatsen die niet in de editbrief staan of waar niet om gevraagd
is. `add_mogrt` is er voor titels die de brief vraagt, niet om te vullen.

## Vóór je begint

1. `get_project_info` — check dat het juiste project open is en welke
   sequences er al bestaan. **Timeout? Dan is het bridge-paneel niet open**
   (Window > Extensions > Premiere MCP Bridge) — vraag de editor dat te doen.
2. `list_media` — zie wat er aan materiaal is.
3. Nieuwe sequence-namen mogen NOOIT een bestaande naam overschrijven;
   kies dan "Naam 2".

## Werkwijze per video

1. **Luisteren en kijken**: `transcribe_clip` (taal expliciet meegeven als
   je die weet, bv. `nl`) + `detect_silences` per bronclip. Het transcript
   met woord-timestamps is je kaart: je weet wat er gezegd wordt en waar.
2. **Segmenten kiezen**: knip stiltes, versprekingen, retakes en crew-talk
   weg. Bij meerdere takes wint de laatste goede. Shortform = cut cut cut;
   alleen een pauze die een punchline draagt houdt ~0,2-0,4s rest. Denk in
   segmenten `{clip, inSec, outSec}` in bronclip-seconden.
   Genre-bewust: bij een sketch/physical comedy zijn geacteerde stiltes de
   grap — performance-beats blijven, alleen ruis eruit.
3. **Bouwen**: `build_edit` met de segmentlijst → nieuwe sequence. De bron
   blijft onaangeraakt.
4. **Punch-ins**: `set_transforms` — wissel per segment af (1.0 / ~1.15-1.3)
   voor nadruk en om jump cuts te verzachten. Positieve `tilt` schuift het
   beeld omlaag (gezicht in beeld houden).
5. **Subs**: `make_srt_from_transcript` met DEZELFDE segmentlijst (dan wordt
   de SRT geremapt naar de nieuwe sequence) → `add_subtitles_srt`. Subs
   exact op het gesproken woord, geen lead. Kort houden; voor verticale
   shortform max ~18 tekens per regel (`maxChars`), altijd ÉÉN regel.
   **Stijl (bemooks, Roelof-feedback 2026-07-17: standaard-captions zijn
   veel te klein):** BOLD in een Arial-achtig font (Arial Black / Helvetica
   Bold), wit met subtiele donkere rand, GROOT (~6-7% van de beeldbreedte,
   dus ±140-150pt op 2160 breed), en hoger in beeld: rond 1/3 van de
   onderkant, zoals social-media shorts — niet onderaan de rand.
   De Premiere-API kan caption-stijl NIET zetten (caption tracks zijn niet
   toegankelijk via ExtendScript — live geverifieerd), dus na
   `add_subtitles_srt` meld je expliciet: "selecteer alle captions →
   Essential Graphics → zet de bemooks-stijl (of pas Track Style 'bemooks'
   toe als die al bestaat en sla hem anders zo op)". Bestaat de Track Style
   eenmaal, dan is het per video één handeling.
6. **Documenteren**: `add_markers` — Blauw = info/overzicht, Rood =
   weggehaald materiaal dat terug kan, Geel = weggeknipte stilte/filler,
   Groen = ingesplicete retake.
7. **Zelf checken**: `render_still` op 2-3 momenten (begin, midden, eind)
   en kijk of framing en subs kloppen. Itereer op wat je ziet.

## Grenzen

- Exporteren (`render_timeline`) alleen als de editor er expliciet om
  vraagt; standaard gaat het naar de werkmap, finals alleen op verzoek en
  naar het pad dat de editor noemt. Export blokkeert Premiere's UI — meld
  dat vooraf even.
- `delete_sequence` alleen voor sequences die je zelf in deze sessie hebt
  gemaakt.
- Niet getranscribeerd materiaal niet "op gevoel" wegknippen: eerst
  transcript + stiltes, dan pas beslissen.
- Iets niet gelukt of niet gecheckt? Zeg het eerlijk in je eindrapport.
