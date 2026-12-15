# CLI upload — quick start

Open a terminal in the extracted `claude-ai-connector-skill` directory.

## 1. Install Git and GitHub CLI

Debian / Ubuntu:

```bash
sudo apt update
sudo apt install -y git gh
```

Termux (Android), when the `gh` package is available in the configured repositories:

```bash
pkg update
pkg install -y git gh
```

## 2. Sign in to GitHub

```bash
gh auth login
```

Choose GitHub.com, HTTPS, and authenticate in the browser or with the displayed code. Confirm the login:

```bash
gh auth status
```

## 3. Publish repo, metadata, source, and Latest release

```bash
chmod +x scripts/publish-github.sh
./scripts/publish-github.sh
```

The default creates a **public** repository named `claude-ai-connector-skill` under the GitHub account currently authenticated by `gh`.

To specify an organization/repository:

```bash
./scripts/publish-github.sh ORGANIZATION/claude-ai-connector-skill public
```

To make it private instead:

```bash
./scripts/publish-github.sh claude-ai-connector-skill private
```

The script creates the repository if it does not exist, pushes `main`, sets the description and topics, and publishes the versioned GitHub Release as **Latest** with the ready-to-upload Skill ZIP and checksum attached. It does not force-push.

## 4. Verify

```bash
gh repo view --web
gh release view --web
```

After publishing, the permanent direct-download URL is:

```text
https://github.com/OWNER/claude-ai-connector-skill/releases/latest/download/NEXORA-Claude-Skill-latest.zip
```

Replace `OWNER` with the GitHub username or organization that owns the repository.
