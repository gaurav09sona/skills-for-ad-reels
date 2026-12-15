"""Tests for scripts/security.py — SSRF-safe URL validation."""

from __future__ import annotations

import unittest

from helpers import REPO  # noqa: F401  (sets sys.path)

from security import UrlSecurityError, looks_executable, redact_url, validate_url


def fake_resolver(mapping):
    def resolve(host):
        if host in mapping:
            return mapping[host]
        raise OSError(f"no such host {host}")
    return resolve


PUBLIC = fake_resolver({"example.com": ["93.184.216.34"]})


class TestValidateUrl(unittest.TestCase):
    def test_public_https_ok(self):
        self.assertEqual(
            validate_url("https://example.com/page", resolver=PUBLIC),
            "https://example.com/page",
        )

    def test_http_ok(self):
        validate_url("http://example.com", resolver=PUBLIC)

    def test_non_http_scheme_rejected(self):
        for url in ("ftp://example.com", "file:///etc/passwd", "javascript:alert(1)", "gopher://x"):
            with self.assertRaises(UrlSecurityError):
                validate_url(url, resolver=PUBLIC)

    def test_embedded_credentials_rejected(self):
        with self.assertRaisesRegex(UrlSecurityError, "credentials"):
            validate_url("https://user:pass@example.com", resolver=PUBLIC)

    def test_malformed_rejected(self):
        with self.assertRaises(UrlSecurityError):
            validate_url("https://", resolver=PUBLIC)

    def test_localhost_blocked_by_default(self):
        for url in ("http://localhost:3000", "http://foo.localhost", "http://127.0.0.1", "http://[::1]/"):
            with self.assertRaises(UrlSecurityError):
                validate_url(url)

    def test_localhost_allowed_with_flag(self):
        validate_url("http://localhost:3000", allow_private=True)
        validate_url("http://127.0.0.1:8080", allow_private=True)

    def test_private_ranges_blocked(self):
        for ip in ("10.0.0.5", "172.16.1.1", "192.168.1.1", "169.254.1.1", "0.0.0.0"):
            with self.assertRaises(UrlSecurityError):
                validate_url(f"http://{ip}/")

    def test_metadata_service_blocked_even_with_private_flag(self):
        with self.assertRaisesRegex(UrlSecurityError, "metadata"):
            validate_url("http://169.254.169.254/latest/meta-data/", allow_private=True)
        with self.assertRaisesRegex(UrlSecurityError, "metadata"):
            validate_url("http://metadata.google.internal/", allow_private=True)

    def test_dns_rebinding_to_private_blocked(self):
        evil = fake_resolver({"evil.example": ["93.184.216.34", "10.0.0.1"]})
        with self.assertRaises(UrlSecurityError):
            validate_url("https://evil.example", resolver=evil)

    def test_ipv6_mapped_ipv4_private_blocked(self):
        with self.assertRaises(UrlSecurityError):
            validate_url("http://[::ffff:192.168.0.1]/")

    def test_unresolvable_host_rejected(self):
        with self.assertRaisesRegex(UrlSecurityError, "resolve"):
            validate_url("https://nope.invalid", resolver=fake_resolver({}))


class TestHelpers(unittest.TestCase):
    def test_looks_executable(self):
        self.assertTrue(looks_executable("https://x.com/setup.exe"))
        self.assertTrue(looks_executable("https://x.com/a/b/install.sh"))
        self.assertFalse(looks_executable("https://x.com/photo.webp"))
        self.assertFalse(looks_executable("https://x.com/app.js"))

    def test_redact_url(self):
        self.assertEqual(redact_url("https://x.com/p?token=abc"), "https://x.com/p?[redacted]")
        self.assertEqual(redact_url("https://x.com/p"), "https://x.com/p")


if __name__ == "__main__":
    unittest.main()
