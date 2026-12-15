# Render timings (moved from frontmatter)

Measured on an Apple M4 Pro: the 21 s 1080p example renders in 51-54 s (11.7 frames/s, 4 headless tabs on the GPU, lossless PNG). Drafts with JPEG frames are about 3x faster. Through HyperFrames (bunx hyperframes@0.9.15, 8 workers) it takes 22.5 s. Software GL without a GPU runs at about 1 frame/s. Narration through varg uses ElevenLabs; run estimate_cost first.
