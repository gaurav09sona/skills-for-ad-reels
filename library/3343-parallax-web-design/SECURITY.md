# Security Policy

## Reporting

Report suspected vulnerabilities through GitHub private vulnerability
reporting (Security → Advisories → "Report a vulnerability") on this
repository. Do not open public issues for security reports. You should
receive an acknowledgement within 7 days.

## Security boundaries of this tool

### FFmpeg supply chain
- Downloads are pinned to a specific BtbN/FFmpeg-Builds release tag with
  SHA-256 values committed in `scripts/install_ffmpeg.py`.
- Downloads are HTTPS-only, size-limited, checked **before** extraction,
  and never executed unverified. Archive extraction rejects path traversal,
  absolute paths, and links, with file-count and expanded-size limits.
- `--require-system` disables downloads entirely.
- CI never downloads FFmpeg; it uses distro packages where needed.

### Reconnaissance (SSRF)
- `inspect_site.py` accepts only http/https, rejects embedded credentials,
  resolves hostnames, and blocks loopback/link-local/private/reserved/
  metadata addresses by default. Redirects are revalidated hop-by-hop.
- `--allow-private-network` is an explicit opt-in for internal sites the
  operator is authorized to inspect. Cloud metadata services are blocked
  unconditionally.
- Executable downloads are aborted; subresource fetching stops past
  `--max-download-bytes`; nothing downloaded is ever executed.

### Subprocesses
- All subprocess invocations use argument arrays (never `shell=True`) with
  timeouts and captured, sanitized errors.

### Inputs
- Source videos are validated by magic bytes and size limits before any
  processing — file extensions are not trusted.

### Configuration
- Environment variables cannot bypass network or checksum controls.
  `SOURCE_DATE_EPOCH` only affects manifest timestamps (reproducibility).

### Generated output
- Starters make no external requests beyond their own frame sequence, ship
  no analytics or telemetry, and contain no runtime dependencies.

## Clean-room / content boundaries

The reconnaissance tooling records evidence for reimplementation. It must
not be used to bypass authentication, paywalls, or bot protections, and the
generated provenance report (`PROVENANCE.md`) lists materials that are never
to be reproduced automatically (trademarks, copyrighted copy, proprietary
code, protected content, customer data, tracking identifiers, licensed
fonts).

## Supported versions

Only the latest release receives security fixes.
