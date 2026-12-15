# Dreamina CLI provider

Use the official `dreamina` CLI. Install it from the official endpoint when absent:

```bash
curl -s https://jimeng.jianying.com/cli | bash
```

Authenticate directly with the official CLI:

```bash
dreamina login
```

Do not automate, copy, inspect, or commit the OAuth credential store.

## Configuration

Set optional local environment variables:

- `DREAMINA_CLI`: executable path when `dreamina` is not on `PATH`
- `DREAMINA_SESSION`: numeric session ID

Do not place secrets in `.env.example`, project manifests, prompts, logs, or source code.

## Adapter

Create a JSON job and dry-run it:

```powershell
python scripts/dreamina_provider.py submit job.json
```

Spend credits only with explicit authorization:

```powershell
python scripts/dreamina_provider.py submit job.json --execute
```

Other operations:

```powershell
python scripts/dreamina_provider.py doctor
python scripts/dreamina_provider.py credit
python scripts/dreamina_provider.py poll SUBMIT_ID --download-dir OUTPUT
python scripts/dreamina_provider.py list --status success
```

Supported job kinds:

- `text2image`
- `image2video`
- `frames2video`
- `multiframe2video`
- `multimodal2video`
- `text2video`

The adapter accepts only documented flags and rejects unknown keys. Keep generation records in the project, but sanitize CLI output before writing logs.
