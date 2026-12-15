# Zero-Asset Mode

A prompt alone is enough to start a project. `create_project.py` produces a world brief, characters, dialogue, six-scene storyboard and an initial absolute-time motion plan. The audio director then synthesizes available dialogue, procedural music, ambience and effects; the analyzer creates per-frame audio controls; the 3D runtime renders the current procedural character/world; FFmpeg muxes the master audio and QA verifies both streams.

## Local voice policy

Piper models are downloaded only at runtime, never bundled into the Skill ZIP. The upstream Piper voice catalogue does not list Indonesian. NEXORA therefore uses a compatible language-matched Piper model when one exists, otherwise a system guide voice (eSpeak/SAPI) or an explicitly configured licensed TTS connector. The guide voice is synthetic and is not represented as studio-quality dialogue. A user-supplied recording takes priority over all TTS.

## Quality boundary

Procedural models are useful for zero-asset previsualization and simple 3D scenes. They do not replace a hand-authored anime character mesh, rig, facial blendshape set, or mocap-quality motion library. For final character animation, supply a compatible VRM/VRMA or install an appropriately licensed model/motion pack.
