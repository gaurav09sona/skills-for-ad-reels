# Magnific MCP workflow

Server: `https://mcp.magnific.com` (Streamable HTTP with OAuth).

Use the tools exposed by the host, regardless of their namespace prefix. This is an **MCP client workflow**, not a new MCP server or a wrapper around the website. The host owns login, token refresh, and transport. Browser sign-in may be necessary during OAuth setup; generation and asset operations do not use browser automation.

Tool shapes below were checked against the live server on 2026-09-12. Discover the current schema before execution; the catalog, models, and prices can change. Never reuse account-specific identifiers from another run.

## Verify and import

1. List the connected server's tools; make a read-only `account_balance` call. A configured server is insufficient if its tools are absent from the current task.
2. For a local PNG call `creations_request_upload` with `{"mimeType":"image/png"}`. HTTP PUT the file's raw bytes to the returned `proxyUploadUrl` with `Content-Type: image/png`. Do not add the MCP bearer token to the presigned target and do not put file bytes into JSON.
3. After a successful PUT, call `creations_finalize_upload` with the returned `path`. `visible:false` is useful for intermediate sheets. Use the returned creation identifier in later calls. If a PUT fails, follow the returned retry instructions; currently a fresh target is required.
4. Use `images_generate` for a new reference when it is the selected image provider. It returns opaque images. Chain `images_remove_background` for real alpha; requesting transparency in the prompt alone is insufficient.

Do not persist signed asset URLs in public source control. Store private run state outside the skill checkout, and use durable local files for exports.

## Generate a source animation

- `video_plan` receives the raw user request as `prompt`, plus optional `durationHint`, `styleHint`, `aspectRatioHint`, and `referenceIdentifiers`.
- Resolve its recommended model with `video_models_list`. If the user named a model, preserve that choice and copy the exact current `slug` from the catalog.
- Read the model's actual duration, aspect ratio, resolution, audio, and start/end-frame capabilities. Unsupported reference combinations must not be silently dropped.
- Call `simulate_cost` with `tool:"video_generate"` and the exact planned arguments. Check account balance and the user's budget. A generation request authorizes normal generation within its scope; do not turn the skill into an automatic retry/spending loop.

Illustrative `video_generate` arguments (replace angle-bracket values with actual discoveries):

```json
{
  "slug": "<slug-from-video_models_list>",
  "prompt": "Animate this exact character walking in place, facing right. Include both alternating steps, opposing arms, consistent proportions and a fixed camera. Keep the full body visible. Plain uniform background, no scenery or text.",
  "duration": 6,
  "aspectRatio": "1:1",
  "resolution": "<supported-resolution>",
  "keyframes": {
    "start": {"type": "image", "url": "<reference-creation-identifier>"},
    "end": {"type": "image", "url": "<reference-creation-identifier>"}
  }
}
```

Only send `end` if the model supports it and it fits the action. An idle end reference can make the character stop; a contact pose may be a better loop reference. `url` can be an asset URL or a creation identifier, **never a creation-page `webUrl`**. Fields belong at the root; the website's copied JSON with nested `parameters` and `start_image` is not the MCP schema. Do not send a guessed `steps` parameter.

Store the returned identifier immediately. Use `creations_wait` with `identifiers:[...]` and `timeoutSeconds:25` or the live schema's limit. Respect `poll_after_seconds`. Do not regenerate a job because it is slow or a response was uncertain. Recover its status or locate it in `creations_search` before retrying.

## Retrieve and review

- `creations_get`: full metadata and original-resolution asset URL for one `creationIdentifier`.
- `creations_search`: locate an existing result before generating a duplicate. Filter narrowly by date, video type, and prompt/name when applicable.
- `video_metadata`: actual duration, dimensions, FPS, codec, and audio. The UI's duration selection and creation metadata may differ from the encoded file; probe the download too.
- `video_analyze`: optional read-only motion/continuity analysis. Treat it as supporting evidence; inspect the actual exported frames and playback.
- Before downloading a creation, call `creations_register_download` when available, then save its original asset URL to the authorized local output path.
- UI-capable MCP clients can use `creations_show`; headless clients can return the creation's `webUrl` and local deliverables. Do not use computer automation to open or scrape the result.

Approximate source duration is usually sufficient for sprite extraction. If exact timing was requested, `video_cut` or constant-factor `video_speed` can edit an existing result without another video generation. Query the current cost and verify the resulting file; container/audio duration can differ by a few frames.

## Transparent selected frames

Prepare the full-resolution grid using the local helper, upload it, and call:

```json
{"tool":"images_remove_background","arguments":{"creationIdentifier":"<uploaded-sheet>"}}
```

The JSON above is for `simulate_cost`. After checking its result, call `images_remove_background` with the inner arguments. Wait for the returned output identifier, register the download when supported, and download the PNG. Check dimensions, alpha, and all occupied cells before packaging. Inspect gaps between limbs and the tail outline over light and dark backgrounds. Background removal can change edges or lose subjects; it is not proof of pixel identity.

If batch segmentation loses a pose, use the selected single-frame PNGs instead and reassemble their transparent results into an identical grid. Preserve source order, cell size, and placement. Do not resize or independently center those results.

## When connection setup fails

Use supported client configuration and OAuth login. If a current task still lacks callable tools, reconnect/reload or restart the client as supported. Report the specific blocker; do not substitute the website, another provider, a nested agent session, or a credential-harvesting script. An explicit application security prompt remains for the user.

Official references: [Magnific MCP](https://docs.magnific.com/modelcontextprotocol), [Codex MCP](https://developers.openai.com/codex/mcp), [Claude Code MCP](https://code.claude.com/docs/en/mcp).
