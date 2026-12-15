# PremiereCopilot tools: what to use for what

Every tool below belongs to the `premierecopilot` MCP server: its fully qualified name is `premierecopilot:<tool>` (for example `premierecopilot:timeline_read`). Some clients add their own prefix; match on the server and the tool name, never on another server's tool with a similar name.

The exact schemas live in the tools themselves: read them. This file says **which one to pick** and **what trips you up**.

## Read before acting
| Need | Tool |
|---|---|
| active sequence, frame rate, format | `timeline_get_active` |
| clips, tracks, times (ids come from here) | `timeline_read`, right before every change |
| actual effects, positions, volumes | `timeline_read_effects` |
| look at a frame | `timeline_see_frame` |
| exported video preview to measure | `timeline_preview` or `timeline_export` |
| project transcript | `premierecopilot_get_transcription` |
| what's in the footage (B-roll) | `premierecopilot_index_clips` then `premierecopilot_get_clip_descriptions` |

## Edit
| Step | Tool |
|---|---|
| cutting dead air | `premierecopilot_jump_cut` |
| content-based first cut | `premierecopilot_rough_cut_analyze` then `premierecopilot_rough_cut_apply` |
| short clips from a long video | `premierecopilot_smart_virals_analyze` then `premierecopilot_smart_virals_create` |
| multicam podcast (cut to whoever is speaking) | `premierecopilot_podcast` |
| cuts, moves, volumes, markers, transitions | `timeline_edit` (grammar described in the tool) |
| new sequence built from scratch | `timeline_create_edit` |
| punch-ins and animated zooms | `premierecopilot_auto_zoom`, or `timeline_transform` for precise control |
| going 9:16 | `timeline_reframe` |
| captions | `premierecopilot_caption_styles` (pick), then `premierecopilot_captions` |
| music | `premierecopilot_get_music` |
| syncing audio and picture | `premierecopilot_smart_sync` |
| effects (Lumetri, blur...) | `timeline_edit_effects` |
| new still image (background, title card, frame) | `premierecopilot_design_image` (`place=false` to preview options first) |
| animated titles, graphics, kinetic type | `premierecopilot_vibe_motion_brief` then `premierecopilot_vibe_motion_render` |
| export | `timeline_export_formats` then `timeline_export` |

## Known traps
- **Transcription costs credits** (`premierecopilot_run_transcription`): ask before running it. Never pass `language`: it's detected automatically, and a forced language makes the engine translate.
- **Tools act immediately** with no guaranteed undo: on a project that matters, duplicate the sequence first (`project_duplicate_sequence`).
- **Read back after every change to an effect, position or volume** (`timeline_read_effects`, `timeline_see_frame`): don't assume the value you asked for is the value applied.
- **DaVinci Resolve**: the API offers no clip volume, reframing, transforms, effects or titles. The tools say so; offer an alternative instead of retrying.
- **A tool is missing or broken**: report it, don't work around it through another channel.
