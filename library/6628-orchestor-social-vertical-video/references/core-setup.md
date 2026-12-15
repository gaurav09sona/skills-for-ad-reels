# Connect to Orchestor

Use the Orchestor MCP connection when the tools needed for the task are available and authorized for the intended workspace. Otherwise use the `orc` CLI. Check the connection and workspace before quoting or submitting work. Keep the workspace and job ID together if you resume on another connection.

## MCP

Connect to `https://mcp.orchestor.io/mcp` over hosted HTTP. Complete OAuth in the client and select the workspace on the consent screen. Reauthorize the connection if it points to the wrong workspace. CLI login and MCP authorization are separate.

| CLI operation | MCP tool |
| --- | --- |
| `orc image models list` / `orc image models get` | `image_models_list` / `image_models_get` |
| `orc video models list` / `orc video models get` | `video_models_list` / `video_models_get` |
| `orc image generate` / `orc video generate` | `generate_image` / `generate_video` |
| `orc jobs list` / `orc jobs status` | `jobs_list` / `jobs_status` |
| `orc jobs result` / `orc jobs events` / `orc jobs cancel` | `jobs_result` / `jobs_events` / `jobs_cancel` |
| Wait for a submitted job | `jobs_wait`, then `jobs_result` when complete |
| `orc tts models list` / `orc tts models get` / `orc tts voices list` | `tts_models_list` / `tts_models_get` / `tts_voices_list` |
| `orc tts generate` / `orc stt transcribe` / `orc voice change` | `tts_generate` / `stt_transcribe` / `voice_change` |
| `orc music models list` / `orc music models get` | `music_models_list` / `music_models_get` |
| `orc music generate` / `orc music generate-default` | `music_generate` / `music_generate_default` |
| `orc files upload-url create` | `upload_url_create` |
| `orc media-imports create` / `orc media-imports get` | `media_imports_create` / `media_imports_get` |

Use the exposed tool schema for exact parameters. For other read operations, use `search_tools` with a description of the operation, call `get_tool_schema` for the returned name, then call `execute_tool` with that name and its arguments. This discovery path only exposes read operations. For writes, use the directly exposed tool or switch to the CLI before submitting.

## CLI

Install from the shell where the agent runs, then sign in and verify the connection.

```bash
curl -fsSL https://orchestor.io/install | sh
orc auth login
orc status
```

List accessible workspaces and select the requested one. Replace `WORKSPACE_ID` with its ID. Use `--workspace WORKSPACE_ID` on a command to target that workspace for one request.

```bash
orc workspaces list
orc workspace use WORKSPACE_ID
```

If the user has several workspaces and the intended one is unclear, ask which one to use before submitting a paid job. In CI, inject `ORCHESTOR_API_KEY` from the secret store and pass `--workspace` explicitly. Use supported commands for authentication and diagnosis. Never open or print credential files or tokens.

Use `orc --help` and `orc agent-help` to inspect the installed CLI. Update it with the installer if a documented root command is missing.

- [CLI reference](https://www.orchestor.io/docs/en/cli)
- [MCP setup](https://www.orchestor.io/docs/en/mcp)
