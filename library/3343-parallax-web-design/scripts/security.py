"""URL and network safety for reconnaissance. Stdlib-only.

Policy (applies before navigation and again on every redirect hop):
- HTTP/HTTPS only.
- No embedded credentials, no malformed URLs.
- Hostnames are resolved; loopback, link-local, private, reserved,
  multicast, unspecified, and cloud metadata addresses are blocked unless
  the caller explicitly passes allow_private=True (--allow-private-network).
- Clear errors that never echo local secrets.
"""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit

# Cloud metadata services — always suspicious targets for SSRF.
METADATA_HOSTS = {
    "169.254.169.254",   # AWS/GCP/Azure/OpenStack
    "metadata.google.internal",
    "100.100.100.200",   # Alibaba
    "fd00:ec2::254",     # AWS IPv6
}

EXECUTABLE_SUFFIXES = {
    ".exe", ".msi", ".bat", ".cmd", ".com", ".scr", ".ps1",
    ".sh", ".apk", ".dmg", ".pkg", ".deb", ".rpm", ".jar",
}


class UrlSecurityError(ValueError):
    """Raised when a URL fails the safety policy."""


def _default_resolver(host: str) -> list[str]:
    infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    return sorted({info[4][0] for info in infos})


def _classify_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> str | None:
    """Return a human-readable reason the IP is blocked, or None if public."""
    if ip.is_loopback:
        return "loopback"
    if ip.is_link_local:
        return "link-local"
    if ip.is_private:
        return "private"
    if ip.is_reserved:
        return "reserved"
    if ip.is_multicast:
        return "multicast"
    if ip.is_unspecified:
        return "unspecified"
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        return _classify_ip(ip.ipv4_mapped)
    return None


def validate_url(url: str, *, allow_private: bool = False, resolver=None) -> str:
    """Validate a URL for safe fetching. Returns the URL unchanged on success.

    Raises UrlSecurityError with an actionable message otherwise.
    """
    resolver = resolver or _default_resolver
    try:
        parts = urlsplit(url)
    except ValueError as exc:
        raise UrlSecurityError(f"malformed URL: {exc}")

    if parts.scheme.lower() not in ("http", "https"):
        raise UrlSecurityError(
            f"only http/https URLs are allowed (got scheme '{parts.scheme or 'none'}')"
        )
    if parts.username or parts.password:
        raise UrlSecurityError("URLs with embedded credentials (user:pass@host) are not allowed")
    host = parts.hostname
    if not host:
        raise UrlSecurityError("URL has no hostname")

    if host.lower().rstrip(".") in METADATA_HOSTS:
        raise UrlSecurityError(f"'{host}' is a cloud metadata service — blocked")

    if host.lower() in ("localhost",) or host.lower().endswith(".localhost"):
        if not allow_private:
            raise UrlSecurityError(
                "localhost is blocked by default. Pass --allow-private-network to inspect "
                "an internal site you are authorized to test."
            )
        return url

    # Literal IP or DNS resolution.
    try:
        ips = [ipaddress.ip_address(host.strip("[]"))]
    except ValueError:
        try:
            ips = [ipaddress.ip_address(a) for a in resolver(host)]
        except (socket.gaierror, OSError) as exc:
            raise UrlSecurityError(f"could not resolve hostname '{host}': {exc}")
        if not ips:
            raise UrlSecurityError(f"hostname '{host}' resolved to no addresses")

    for ip in ips:
        reason = _classify_ip(ip)
        if reason and not allow_private:
            raise UrlSecurityError(
                f"'{host}' resolves to a {reason} address ({ip}). Blocked by default; pass "
                f"--allow-private-network only for internal sites you are authorized to inspect."
            )
        if str(ip) in METADATA_HOSTS:
            raise UrlSecurityError(f"'{host}' resolves to a cloud metadata address — blocked")
    return url


def looks_executable(url: str) -> bool:
    """True when a URL path ends in an executable/installer suffix."""
    path = urlsplit(url).path.lower()
    return any(path.endswith(suffix) for suffix in EXECUTABLE_SUFFIXES)


def redact_url(url: str) -> str:
    """Strip query strings and fragments (used with --redact)."""
    parts = urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}{parts.path}"
    if parts.query or parts.fragment:
        return base + "?[redacted]" if parts.query else base
    return base
