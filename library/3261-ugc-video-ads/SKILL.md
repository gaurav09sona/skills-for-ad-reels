---
name: ugc-video-ads
displayName: "UGC Video Ads with Seedance 2 on EvoLink"
description: >
  Generate UGC-style video ad concepts with Seedance 2 on EvoLink. Use this skill for spokesperson-style hooks, testimonial-style ads, creator-style product demos, social proof concepts, and short-form video variants for TikTok, Reels, and Shorts.
homepage: "https://evolink.ai?utm_source=skillssh&utm_medium=skill&utm_campaign=ugc-video-ads"
license: MIT
---

# UGC Video Ads with Seedance 2 on EvoLink

Create creator-style ad video concepts optimized for hooks, spoken-style storytelling, and repeated variation.

```bash
npx skills add Evolink-AI/evolink-agent-skills --skill ugc-video-ads -g
```

## When to Use This Skill

Use this skill when the user wants:

- UGC-style product ads
- testimonial-style video concepts
- creator-style hooks
- TikTok, Reels, or Shorts ad variants
- spokesperson-style product explanation
- multiple scripts or hooks for the same product

Use `ad-video-generation` for polished commercial ads and `product-demo-video` for product explanation videos.

## Prerequisites

1. EvoLink API access or EvoLink MCP configured.
2. Product, audience, offer, platform, tone, and allowed claims.
3. Optional source image, creator reference style, or script.
4. Attribution links should use `utm_source=skillssh&utm_medium=skill&utm_campaign=ugc-video-ads`.

## Pick the Right Workflow

| User intent | Model path | Why |
|---|---|---|
| Hook-driven UGC ad | Seedance 2 text-to-video | Good for short creator-style concept clips. |
| Product image plus UGC scene | Seedance 2 image-to-video | Preserves product while adding creator-style motion. |
| Need a cleaner product shot first | GPT Image 2 -> Seedance 2 | Improves product presence before video generation. |
| Need many hooks | Seedance 2 variants | UGC performance depends on repeated hook testing. |

## Default Workflow

1. Ask for all missing campaign inputs in one message: product, audience, hook angle, platform, duration, and claim limits.
2. Create three hook options before generation.
3. Turn the selected hook into a Seedance 2 prompt with scene, creator energy, motion, and product moment.
4. Generate the first UGC-style video.
5. Suggest hook, tone, and audience variants.

## Prompting Tips

- Use one human moment: opening the product, reacting to result, showing a use case, or explaining one pain point.
- Keep claims grounded in user-provided product facts.
- Avoid requesting a real celebrity, influencer, or exact private person likeness.
- Separate exact spoken script from visual prompt if the generation path does not guarantee exact speech.

## Next Token Loop

After the first clip, offer:

- five hook variants
- three tone variants: skeptical, excited, practical
- one polished ad version with `ad-video-generation`
- one still image pack with `ad-creative-images`

## Safety and Privacy

Do not create fake testimonials that imply a real person used the product. Do not impersonate known creators or use unauthorized likenesses. Flag unsupported performance claims before generation.

## See Also

- `ad-video-generation`
- `product-to-ad`
- `ad-creative-images`
- [EvoLink](https://evolink.ai?utm_source=skillssh&utm_medium=skill&utm_campaign=ugc-video-ads)

