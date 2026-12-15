# Intake — the one question when the config is incomplete

Users often say only "make me a video about X". If left alone, the model invents
the style, ratio, AND duration (it could become 10 minutes). Before writing
anything, if the config is not complete, ask **one** question that covers the
gating fields. Skip anything the user already stated. If a reference video
exists, take its rhythm (Law #3), not its skin.

Use your agent's question mechanism if it has one; otherwise write the list and
wait for answers.

## The gating fields

| Field | Options | Default if "up to you" |
|---|---|---|
| Type | opener/promo · bumper · intro · kinetic typography · explainer · title | infer from the request |
| Ratio | 16:9 (YouTube/screen) · 9:16 (Reels/TikTok/Shorts) · 1:1 | 16:9 |
| Duration | 15 · 30 · 60 · 90 s | 30 s (opener), 60 s (explainer) |
| Audio | none · VO (sent later) · music only | none, but still write the VO script for explainers |
| Assets | how they come: **generate with GPT image** · user uploads · stock · none | GPT image, ask the count |
| Asset count | a number (e.g. 10) | derive from scenes, then confirm |

For explainers also confirm the **style** (see `references/styles.md` explainer
styles) with a one-line recommendation.

## Recommended one-shot question

> Before I build, four quick things (skip any you don't care about):
> 1. **Type & ratio** — opener / explainer / bumper …, and 16:9 or 9:16?
> 2. **Duration** — 15 / 30 / 60 / 90 s?
> 3. **Audio** — none, VO you'll send later, or music only?
> 4. **Assets** — should I generate them with GPT image (I'll give you
>    ready-to-paste prompts and a count to approve), or will you upload your own?

## Not asked

- Captions: default off.
- On-screen player: default off (autoplay + loop; `?debug=1` to scrub).

## Duration guard

Follow the brief and VO duration; default short. Scene count follows how the
context changes, not `duration ÷ 6`. Cut excess material rather than stretching
the video. A "10 minute" request → confirm, then split into chapters ≤ 90 s as
separate files.

## After intake

Fill `meta` in the config, draft `brief` (Law #3) and `scenes`, list the
`assets` and confirm the count, then follow the main workflow in `SKILL.md`.
Do not touch code until the brief and rundown are approved.
