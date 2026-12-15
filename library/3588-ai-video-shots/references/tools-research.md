# AI video generation tools: guide for mixing 2-4 AI shots into code-made videos

Checked 2026-10-01 (all web pages read that day; no sign-ups, no paid calls, nothing generated).
Tags: [OFFICIAL] = vendor's own page read directly. [2ND] = reseller/blog/search summary, treat as approximate. [UNCONFIRMED] = could not verify.
Prices change monthly in this market. Re-check the vendor page right before asking for spend.

## 0. Big changes since 2025 (do not use old knowledge)
- OpenAI Sora is DEAD. The Sora app closed 2026-04-26 [2ND https://unifically.com/blogs/sora-api]; the Videos API (sora-2, sora-2-pro) is removed 2026-09-24, no replacement listed [OFFICIAL https://developers.openai.com/api/docs/deprecations].
- Google's newest video model is Gemini Omni (Flash 1.1, GA 2026-08-27 per 2ND sources). Veo is still at 3.1; no "Veo 4" exists [2ND https://pixverse.ai/en/blog/veo-4-release]. Official docs list both: https://ai.google.dev/gemini-api/docs/video
- Newer names: Kling 3.0 / O3, Seedance 2.5 (API 2026-08-07), MiniMax H3 ("Hailuo 3", 2026-07-31), Luma Ray3.2, Wan 3.0 (closed, API-only), Runway Gen-4.5.

## 1. Comparison table

| Tool / model | Access | Price (per second of output unless noted) | Free tier | Max clip / res | Image-to-video | Audio | Notes |
|---|---|---|---|---|---|---|---|
| Google Veo 3.1 (Lite / Fast / Standard) | Gemini API, Vertex, Flow, Gemini app | Lite $0.05 (720p) / $0.08 (1080p); Fast $0.10 / $0.12 / $0.30 (4K); Standard $0.40 (720p and 1080p) / $0.60 (4K). [OFFICIAL https://ai.google.dev/gemini-api/docs/pricing, page "last updated 2026-10-01"] | API: none. Flow: 50 credits/day, 720p max [2ND https://costgoat.com/pricing/google-flow]. Free/Pro output has a visible watermark [2ND] | 4, 6 or 8 s; 1080p and 4K only at 8 s; 16:9 or 9:16 [OFFICIAL https://ai.google.dev/gemini-api/docs/veo] | Yes: first frame, first+last frame, up to 3 reference images [OFFICIAL] | Yes, native (dialogue, SFX, ambience) | Invisible SynthID on all output. Files kept on server only 2 days. |
| Google Gemini Omni Flash 1.1 | Gemini API, Flow, Gemini app | About $0.10 at 720p (OFFICIAL, token billing: $17.50 per 1M tokens, 5,792 tokens/s, https://ai.google.dev/gemini-api/docs/pricing). 360p $0.03, 1080p $0.15, 4K $0.30 [2ND https://fal.ai/models/google/gemini-omni-flash/v1.1/image-to-video] | None on API [OFFICIAL] | Up to 10 s, 360p-4K [2ND] | Yes (text, image, audio, video inputs) | Yes | Good for conversational edits. Minimum duration [UNCONFIRMED]. |
| Kling 3.0 / O3 (Kuaishou) | Web app (kling.ai), API (separate prepaid packs), fal | fal: Kling 3.0 Pro $0.112 audio off, $0.168 audio on, $0.196 voice control; O3 Standard $0.084 / $0.112; 4K $0.42 [OFFICIAL fal page https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video, plus 2ND search summary]. Official API packs $9.80 (100 units) to $7,560 [2ND https://www.cloudzero.com/blog/kling-ai-pricing/] | Basic: about 66 credits/day, watermark, personal use only [2ND] | 3-15 s, 1080p (4K at 30 credits/s) [OFFICIAL https://kling.ai/blog/kling-video-3-0-credit-cost-guide] | Yes: start frame plus optional end frame. On fal the aspect ratio is taken from the start image | Yes, native, multi-speaker | Subscriptions: Standard $6.99 first month then $8.80 (660 cr), Pro $25.99 then $32.56 (3,000), Premier $64.99 then $80.96 (8,000), Ultra $127.99 (26,000). Paid = no watermark + commercial use. First-month prices OFFICIAL blog, renewal prices 2ND. |
| Runway Gen-4.5 | Web app + API (separate credit pools) | 12 credits/s = $0.12/s (credit = $0.01, $10 minimum top-up) [credits OFFICIAL https://docs.dev.runwayml.com/guides/pricing/; dollar value 2ND]. Also hosts Veo 3.1 (20 cr/s silent, 40 with audio), Seedance 2, Wan 3, Kling 3.0, Seedance 2.5 | Free: 125 one-time credits (about 10 s of Gen-4.5) [OFFICIAL https://runway.com/pricing]. Free watermark [UNCONFIRMED] | 2-10 s, 720p; 16:9, 9:16, 1:1, 4:3, 3:4, 21:9 [2ND https://www.krea.ai/models/runway] | Yes (core feature) | No (silent) | Plans: Standard $12/mo annual ($15 monthly) 625 cr; Pro $28 ($35) 2,250 cr; Max $76 ($95) 9,500 cr; paid = no watermark [OFFICIAL]. One login for many models. |
| ByteDance Seedance 2.0 / 2.5 | Dreamina app (global), Jimeng (China), BytePlus API (not in US/CA/UK/AU/NZ per 2ND), fal, Replicate, Runway, Higgsfield | 2.5 at 720p about $0.23/s (Replicate, matching BytePlus launch price) [2ND https://cellcog.ai/blog/seedance-2-5-pricing/]. 2.0 on fal: $0.3024 standard, $0.2419 fast [OFFICIAL https://fal.ai/models/bytedance/seedance-2.0/image-to-video]. Runway: 36-40 credits/s for 2.0 [OFFICIAL] | Dreamina: free daily credits, watermark [2ND] | 2.5: 4-30 s, native 480p/720p only (1080p/4K on resellers are upscales) [2ND]. 2.0: 4-15 s, up to 1080p | Yes: first/last frame plus references | Yes | Strong multi-reference consistency. Uploaded-face rules [UNCONFIRMED]. |
| MiniMax Hailuo 3 (H3) | Hailuo app, MiniMax API, OpenRouter, fal, Runway | $0.08 at 768p, $0.13 at 2K; first 5 reference images free then $0.04 each [2ND https://www.atlascloud.ai/blog/tips/minimax-h3-api-pricing]; Runway 10-15 cr/s [OFFICIAL] | App free credits [UNCONFIRMED] | 5-15 s [OFFICIAL https://openrouter.ai/minimax/hailuo-3], up to 2K | Yes, first/last frame | Optional | Reported open-weight release; terms not confirmed. |
| Luma Ray3.2 | Dream Machine app, "Luma Agents API" | Per clip: 1080p $1.20 for 5 s, $3.60 for 10 s; HDR 2-3x [OFFICIAL https://lumalabs.ai/api] | [UNCONFIRMED] | 5 or 10 s, native 1080p, HDR, 16-bit EXR; up to 16 keyframes | Yes, multi-keyframe | Not listed | Best for grade control/compositing. 5 s minimum. |
| OpenAI Sora 2 | DEAD | n/a | n/a | n/a | n/a | n/a | Do not plan around it. |
| Pika 2.5 | Web app | API [UNCONFIRMED] | Free: 80 credits/mo, 480p, watermark, no commercial use [2ND https://www.eesel.ai/blog/pika-ai-pricing] | [UNCONFIRMED] | Yes | Lip sync | Standard ~$8/mo annual, Pro $28 (first tier with commercial use and no watermark), Fancy $76 [2ND]. Effects-oriented. |
| Higgsfield | Web aggregator (Seedance, Kling, Wan, own Cinema Studio) | Credits: Cinema Studio 25 cr (5 s 720p) / 50 (5 s 1080p); Seedance 2.0 1080p 45 cr per 5 s; Kling 3.0 1080p 12.5 cr per 5 s [2ND https://www.krea.ai/blog/higgsfield-pricing-explained-2026-unlimited-credits-and-real-monthly-costs] | Free: 0 credits, no commercial use [2ND] | 5-10 s | Yes | Via model | Starter $19 (270 cr; fast/mini Seedance only; no commercial use per one 2ND source), Plus $47 annual / $59 monthly (1,200), Ultra $99 / $129 (3,000). Credits expire; re-rolls cost extra. API [UNCONFIRMED]. |
| Wan 2.2 (open, Apache 2.0) | Download, fal, ComfyUI | Wan 2.2 about $0.03/s at 480p; Wan 2.5 $0.05/s; Wan 3.0 $0.10/s at 720p [2ND https://www.teamday.ai/blog/ai-api-pricing-comparison-2026]. Runway Wan 3: 10 / 20 cr/s (720p/1080p) [OFFICIAL] | Free if self-run | 480p-720p, about 5 s | Yes | No (2.2) | Wan 2.5, 2.6, 2.7, 3.0 are CLOSED (API only); 2.2 is the last open flagship [2ND https://www.atlascloud.ai/blog/tips/is-wan-3.0-open-source] (one other source disagreed on open 3.0 weights; the 2ND source with receipts says closed). |
| LTX-2.3 (Lightricks, open weights) | Download, fal, ComfyUI | fal about $0.04/s [2ND] | Free if self-run | Up to 20 s, 4K/50 fps claimed [2ND] | Yes | Yes | Community licence: free for non-commercial and orgs under $10M revenue [2ND]. Needs 12-32 GB VRAM. A newer LTX may exist [UNCONFIRMED]. |
| HunyuanVideo | Download | [UNCONFIRMED] | Free self-run | | | | Not researched in depth; needs a big NVIDIA GPU. |

## 2. Which one for what

- Best for realistic people: Kling 3.0 Pro (realism, multi-speaker audio, start+end frame). Close second: Veo 3.1 Fast/Standard. This is blog consensus [2ND]; decide with a 2-prompt test, not blogs.
- Best image-to-video from our own designed still: Veo 3.1 (official first frame, last frame and 3 reference images) or Kling 3.0 (start+end frame). Luma Ray3.2 if we want up to 16 keyframes.
- Cheapest per second: Veo 3.1 Lite ($0.05 at 720p, $0.08 at 1080p, official). Next: Kling O3 Standard $0.084, Hailuo H3 $0.08 (768p), LTX 2.3 about $0.04 (less realistic).
- Best free option: Google Flow's 50 daily credits (720p, Veo 3.1, visible watermark): fine for look tests, not final shots. Self-hosting is not practical: no NVIDIA GPU here; Hugging Face ZeroGPU gives free users about 5 GPU-minutes a day [2ND https://toolfreebie.com/hugging-face-spaces-free-gpu/]; Colab free T4 gives about 5 s of 480p in about 20 min with Wan 2.2 GGUF [2ND].
- Best API we could script: Gemini API (Veo 3.1 + Omni; official, one key, async job then download; files vanish after 2 days). Second: fal.ai (one account, Kling/Seedance/Hailuo/Wan/Omni, per-second billing; credits expire after 365 days [2ND]). Runway API is fine but 720p and silent.
- Suggested default: Veo 3.1 Lite for cheap look tests, then finals on Veo 3.1 Fast (1080p $0.12/s) or Kling 3.0 Pro via fal, with our still as first frame. Run the same 2 test prompts on both before committing (about $1-2 total).

## 3. Cost examples: 4 clips x 4 s at 1080p (16 s of output)
One take each. Real work needs re-rolls: multiply by 3-5 and tell the owner up front.

1. Kling 3.0 Pro via fal (min clip 3 s, so 4 s works): audio off $0.112 x 16 = $1.79; audio on $0.168 x 16 = $2.69. With 4 takes per shot: about $7-11.
2. Veo 3.1 via Gemini API: 1080p only supports 8 s, so 4 clips bill as 32 s (or trim to 4 s afterwards). Lite $0.08 x 32 = $2.56; Fast $0.12 x 32 = $3.84; Standard $0.40 x 32 = $12.80. If 720p is acceptable, 4 s clips are allowed: Lite $0.05 x 16 = $0.80; Fast $0.10 x 16 = $1.60.
3. Runway Gen-4.5 (720p only, no native 1080p): 12 cr/s x 16 s = 192 credits = about $1.92 on the API; or inside a Standard plan ($12/mo annual, 625 credits = about 52 s).
For reference: Gemini Omni Flash 1080p $0.15 x 16 = $2.40; Hailuo H3 2K $0.13 x 16 = $2.08; Seedance 2.5 720p about $0.23 x 16 = $3.70; Luma Ray3.2 1080p (5 s minimum): 4 x $1.20 = $4.80.
No money was spent. Re-check every number on the vendor page immediately before the ask.

## 4. Workflow tips (mixing into HyperFrames at 30 fps)

1. Design the first frame ourselves (still in brand indigo/violet, right framing, same desk/character) and feed it as the first frame. Veo and Kling also take a last frame: use it to land on our next scene's first pose or colour.
2. Ask for 4-8 s and trim to 2-4 s; billing is per output second either way, and the best motion is usually mid-clip. Veo 1080p forces 8 s.
3. Keep shots simple: one camera move, one action, slow push or locked-off. Long takes expose drift.
4. Cut on motion: start our code scene on the same beat the AI clip ends; short 4-6 frame dissolve or whip.
5. Colour match in FFmpeg, not only in the prompt. Prompt for "soft indigo and violet practical lighting, shallow depth of field", then grade toward brand colours with a LUT or `eq`/`colorbalance`/`curves`, and add the same grain/vignette as the code scenes so both read as one look.
6. Normalise to our canvas: `ffmpeg -i in.mp4 -vf "fps=30,scale=1920:1080:flags=lanczos" -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4` (use 1080x1920 for 9:16; add `-an` if we use our own sound). Sources are usually 24 fps; plain `fps=30` duplicates frames, which beats motion interpolation (smearing). Upscale 720p with lanczos plus light sharpen and grain to hide softness.
7. Treat AI shots as inserts: background blur, vignette, or a rounded card on our designed background, so softness reads as style.
8. Avoid the AI look: no sustained face close-ups, no fine hand work (typing, handshakes) held long, keep text and logos out of the AI frame (add them in code on top), vary shot lengths, add real grain and slight camera shake, avoid default slow motion, reuse the same first-frame still or reference images for consistency.
9. Log prompt, model, seed, date and cost next to each asset so re-rolls are reproducible.
10. Check platform AI-disclosure rules (LinkedIn, YouTube) before publishing; invisible marks (Google SynthID) are always embedded.

## 5. Traps
- Sora is gone; earlier 2026 blog posts still say "use Sora 2".
- Veo 3.1 files are deleted from Google's server after 2 days. Download at once.
- Veo 1080p and 4K only at 8 s, so a "4 s 1080p" clip bills as 8 s. For 4 s use 720p and upscale, or trim an 8 s clip.
- Veo free/Pro output has a visible watermark; invisible SynthID is always on. Consumer terms reportedly allow commercial use but the watermark makes free output unusable; use the API or a paid tier [2ND https://www.glbgpt.com/hub/can-i-use-veo-3-1-for-commercial-use/].
- People rules (Veo, official): image-to-video, first/last-frame and reference modes allow only `allow_adult`; in the EU, UK, CH and MENA only `allow_adult` is allowed for everything. Every vendor blocks real-person likeness and celebrities; a generic recruiter is fine. Never upload a real person's photo as the first frame. Other vendors' exact people rules not confirmed [UNCONFIRMED].
- Subscription credits and API credits are separate pools at Runway and Kling (Kling API is prepaid packs from $9.80). A $12 plan does not fund a script.
- Kling first-month prices jump on renewal (about +25%) [2ND].
- Seedance 2.5: native 480p/720p only; BytePlus not available in US/CA/UK/AU/NZ; with video input many providers bill input plus output seconds [2ND https://cellcog.ai/blog/seedance-2-5-pricing/].
- "Wan" 2.5-3.0 are closed despite the brand; only 2.2 is Apache 2.0. LTX-2.3 licence has a revenue cap, not plain open source [2ND].
- Without an NVIDIA GPU: local Wan/LTX/Hunyuan is not realistic; free hosted GPUs are too limited, and Colab may cut sessions it sees as abuse.
- Higgsfield, Pika, Dreamina: free tiers are watermarked; cheapest plans often exclude commercial use. Check the exact tier.
- Per-clip pricing (Luma) and re-rolls hide real cost; always compute for our 2-4 s need times 3-5 takes.
- Vendor legal/content pages were not read in full; confirm licence terms before publishing paid campaigns.
- Not confirmed at all: Pika API and duration, Higgsfield API, HunyuanVideo state, Luma free tier, Hailuo free credits, Runway free-plan watermark, Gemini Omni minimum duration.

## Source index
- Gemini API pricing: https://ai.google.dev/gemini-api/docs/pricing
- Veo docs: https://ai.google.dev/gemini-api/docs/veo ; video overview https://ai.google.dev/gemini-api/docs/video
- Flow pricing (2ND): https://costgoat.com/pricing/google-flow
- Kling credit guide: https://kling.ai/blog/kling-video-3-0-credit-cost-guide ; fal Kling 3.0 Pro: https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video
- Runway pricing: https://runway.com/pricing ; API credits: https://docs.dev.runwayml.com/guides/pricing/
- Seedance on fal: https://fal.ai/models/bytedance/seedance-2.0/image-to-video ; 2.5 prices (2ND): https://cellcog.ai/blog/seedance-2-5-pricing/
- Luma API: https://lumalabs.ai/api
- OpenAI deprecations: https://developers.openai.com/api/docs/deprecations
- Hailuo H3 (OpenRouter): https://openrouter.ai/minimax/hailuo-3
- Higgsfield (2ND): https://www.krea.ai/blog/higgsfield-pricing-explained-2026-unlimited-credits-and-real-monthly-costs
- Wan status (2ND): https://www.atlascloud.ai/blog/tips/is-wan-3.0-open-source
