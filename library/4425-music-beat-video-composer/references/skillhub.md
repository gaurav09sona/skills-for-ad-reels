# Manual SkillHub / SkillPay upload

This skill is packaged as a zip for manual upload. No CLI login or upload is required.

## Build the zip

From the skill root:

```bash
python3 scripts/package_skill.py
```

Output:

```text
../dist/music-beat-video-composer-3.0.0.zip
```

The zip root contains `SKILL.md` directly (no extra enclosing folder).

## Upload checklist

1. Sign in to SkillHub and open the publish page.
2. Upload the zip produced by `package_skill.py`.
3. Confirm the listing metadata matches `SKILL.md`:
   - `slug`: `music-beat-video-composer`
   - `displayName`: `Music Beat Video Composer`
   - `version`: `3.0.0`
   - `summary`: short description
   - `license`: `MIT`
4. Optionally upload a 256×256 or larger icon.
5. Submit for review. The platform review usually takes 1–2 business days.

## Limits and rules

- `SKILL.md` is required and must be at the zip root.
- Package size must be ≤ 10 MB.
- File count should be ≤ 200.
- The package must not contain API keys, private keys, tokens, or user-specific absolute paths.
- The slug must be globally unique and is hard to change after publishing. If `music-beat-video-composer` is taken, use a unique variant such as `<your-handle>-music-beat-video-composer`.
- The skill is intentionally lightweight: FFmpeg, PyTorch, All-In-One-Infer, and model weights are installed on the user's machine at runtime, not bundled in the zip.

## Free vs paid listing

The current package is prepared for a **free** listing. It does not contain a payment gate.

If you later want a pay-per-call SkillPay listing, that is a separate integration:

- the skill calls an author-hosted gate endpoint;
- the endpoint returns the platform's payment-required contract (HTTP 402);
- the host agent completes payment and retries with the order number;
- the endpoint verifies payment and returns a token or the paid action.

That requires merchant onboarding, a hosted gate service, and the platform's current payment contract. It is intentionally out of scope for this package.

## What users need

Users install the skill into their agent's skills directory, then follow `SKILL.md` to:

1. run `doctor`;
2. install missing Python/FFmpeg with the host agent;
3. run `bootstrap` after choosing CPU/GPU/MPS;
4. index their clip library and provide music;
5. let the director write the timeline and render the video.

## Support notes

- Windows, Linux, and macOS are supported.
- macOS CPU is first-class; Apple Silicon MPS is experimental.
- The first analysis downloads several GB of model weights.
- No media is uploaded by the skill.
