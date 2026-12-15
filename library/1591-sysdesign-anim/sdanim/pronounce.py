"""Pronunciation fixes applied to narration text before it is spoken.

Neural voices guess at acronyms: "QR" comes out as one syllable, "API" is
hit or miss. We rewrite the text the voice sees (subtitles keep the original):

  * ALL-CAPS words of 2-6 letters (optionally with digits / a plural "s") are
    spelled letter by letter:  API -> "A P I",  QR -> "Q R",  APIs -> "A P I's",
    EC2 -> "E C 2".  Words that are said as words (REST, JSON, CRUD, ...) are
    listed in SAY_AS_WORD and left alone.
  * PRONOUNCE holds whole-word replacements for tech names a voice mangles
    (k8s, nginx, kubectl, OAuth, p99, ...).  Units after numbers are expanded
    (50ms -> "50 milliseconds", 2GB -> "2 gigabytes").

Extend per scene:  class MyScene(NarratedScene): pronounce = {"Kafka": "Kaf-ka"}
or globally by editing the dicts below.
"""
from __future__ import annotations

import re

# Acronyms that are pronounced as a word, so they are NOT spelled out.
SAY_AS_WORD = {
    "REST", "JSON", "YAML", "CRUD", "CORS", "ACID", "BASE", "CAP", "LAN", "WAN",
    "RAM", "ROM", "GIF", "JPEG", "AJAX", "SOAP", "WASM", "NASA", "SAML", "LIFO",
    "FIFO", "RAID", "TOML", "OK", "LOL", "PIN", "SIM", "SWOT", "OKR", "NAT",
    "SCSI", "POSIX", "LINQ", "ASCII", "GUID", "WIKI", "MAC",
    # plain English words written in caps for emphasis
    "NOT", "NO", "YES", "ALL", "AND", "OR", "THE", "ONE", "TWO", "NEVER", "ALWAYS",
    "ONLY", "NOW", "STOP", "GO", "UP", "DOWN", "IN", "OUT", "ON", "OFF", "IS", "IT",
}

# Whole-word, case-sensitive replacements. Values are what the voice reads.
PRONOUNCE = {
    "k8s": "Kubernetes", "K8s": "Kubernetes",
    "nginx": "engine X", "Nginx": "engine X", "NGINX": "engine X",
    "kubectl": "cube control",
    "gRPC": "G R P C",
    "OAuth": "oh auth", "OAuth2": "oh auth 2",
    "SaaS": "sass", "PaaS": "pass", "IaaS": "I as",
    "NoSQL": "no sequel", "MySQL": "my sequel", "PostgreSQL": "postgres",
    "SQLite": "sequel light",
    "etcd": "et-see-dee",
    "CIDR": "cider",
    "ID": "I D", "IDs": "I D's",
    "IPv4": "I P v 4", "IPv6": "I P v 6",
    "WebSocket": "web socket", "WebSockets": "web sockets",
    "e.g.": "for example", "i.e.": "that is", "vs": "versus", "vs.": "versus",
    "CI/CD": "C I, C D",
    "I/O": "I O",
}

UNITS = {
    "ms": "milliseconds", "µs": "microseconds", "us": "microseconds", "ns": "nanoseconds",
    "KB": "kilobytes", "MB": "megabytes", "GB": "gigabytes", "TB": "terabytes", "PB": "petabytes",
    "Kbps": "kilobits per second", "Mbps": "megabits per second", "Gbps": "gigabits per second",
    "rps": "requests per second", "RPS": "requests per second", "QPS": "queries per second",
    "qps": "queries per second", "req/s": "requests per second",
}

_BOOKMARK_SPLIT = re.compile(r"(<bookmark\s*mark\s*=['\"]\w*[\"']\s*/>)")
_ACRONYM = re.compile(r"\b([A-Z][A-Z0-9]{1,5})(s?)\b")
_PCTL = re.compile(r"\b[pP](\d{2}(?:\.\d+)?)\b")                       # p99 -> P 99
_UNIT = re.compile(r"(\d)\s?(" + "|".join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True)) + r")(?![\w/])")


def _spell(m: re.Match) -> str:
    word, plural = m.group(1), m.group(2)
    if word in SAY_AS_WORD or not any(c.isalpha() for c in word):
        return m.group(0)
    if word.isdigit():
        return m.group(0)
    letters = " ".join(word)
    return letters + ("'s" if plural else "")


def _replace_words(text: str, table: dict[str, str]) -> str:
    if not table:
        return text
    keys = sorted(table, key=len, reverse=True)
    pat = re.compile(r"(?<![\w/.-])(" + "|".join(re.escape(k) for k in keys) + r")(?![\w/-])")
    return pat.sub(lambda m: table[m.group(1)], text)


def _fix(part: str, extra: dict[str, str] | None) -> str:
    part = _replace_words(part, {**PRONOUNCE, **(extra or {})})
    part = _UNIT.sub(lambda m: f"{m.group(1)} {UNITS[m.group(2)]}", part)
    part = _PCTL.sub(lambda m: f"P {m.group(1)}", part)
    return _ACRONYM.sub(_spell, part)


def speakable(text: str, extra: dict[str, str] | None = None) -> str:
    """Rewrite narration so the voice says it right. Bookmark tags are kept as-is."""
    return "".join(p if _BOOKMARK_SPLIT.fullmatch(p) else _fix(p, extra)
                   for p in _BOOKMARK_SPLIT.split(text))
