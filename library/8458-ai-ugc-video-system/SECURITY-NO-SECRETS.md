# Security And No-Secrets Policy

This public lead magnet repo is designed to be safe to clone and share.

## What Is Not Included

This repo must not include:

- API keys.
- Access tokens.
- Passwords.
- `.env` files.
- Private client files.
- Local logs.
- Browser profiles.
- Cookies.
- Generated private media.
- Request/response dumps containing private URLs or credentials.

## Allowed Placeholders

Documentation may mention placeholder variables such as:

```text
FAL_KEY
${FAL_KEY}
paste-your-own-fal-key
```

These are placeholders only. Users must bring their own keys.

## Secret Scan

Run this before committing or publishing:

```powershell
powershell -ExecutionPolicy Bypass -File ".\scripts\check-no-secrets.ps1" -Path "."
```

The scan blocks obvious secrets such as hardcoded bearer tokens, OpenAI-style keys, likely API-key assignments, `.env` files, private key files, cookie paths, and log paths.

## If A Secret Is Accidentally Committed

1. Revoke the exposed key immediately.
2. Remove the secret from the repo.
3. Rewrite history if needed.
4. Re-run the no-secrets scan.
5. Create a fresh replacement key only after the public repo is clean.

