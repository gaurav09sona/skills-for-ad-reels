"""Structural and safety contract for the emb-meta-tiktok-creative skill."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SKILL_MD = SKILL_ROOT / "SKILL.md"

PORTABLE_FRONTMATTER_KEYS = {"name", "description", "license", "allowed-tools", "metadata"}
FORBIDDEN_FRONTMATTER_KEYS = {
    "context",
    "agent",
    "paths",
    "hooks",
    "model",
    "effort",
    "user-invocable",
    "disable-model-invocation",
    "disallowed-tools",
    "when_to_use",
    "argument-hint",
    "arguments",
    "background",
    "shell",
    "compatibility",
    "allowed-tools",
}

REQUIRED_FILES = {
    "SKILL.md",
    "THIRD_PARTY_NOTICES.md",
    "agents/openai.yaml",
    "references/evidence-policy.md",
    "references/context-and-claims.md",
    "references/creative-research-and-rights.md",
    "references/performance-diagnosis.md",
    "references/portfolio-planning.md",
    "references/strategy-and-concepts.md",
    "references/visual-production-handoff.md",
    "references/asset-and-policy-qa.md",
    "references/localization-accessibility-provenance.md",
    "references/experiment-and-learning.md",
    "references/video-production-handoff.md",
    "references/runtime-source-registry.md",
    "references/output-contracts.md",
    "scripts/validate_payload.py",
    "scripts/asset_probe.py",
    "assets/contracts-manifest.json",
    "assets/research/tiktok-agentic-hub-55-creative-reconciliation.json",
    "assets/research/meta-tiktok-creative-capability-source-reconciliation.json",
    "evals/evals.json",
    "evals/trigger-cases.json",
    "evals/held-out-v2.json",
}

MODES = {
    "creative-research": "references/creative-research-and-rights.md",
    "context": "references/context-and-claims.md",
    "performance-diagnosis": "references/performance-diagnosis.md",
    "portfolio-planning": "references/portfolio-planning.md",
    "strategy-brief": "references/strategy-and-concepts.md",
    "visual-production": "references/visual-production-handoff.md",
    "asset-qa": "references/asset-and-policy-qa.md",
    "experiment-learning": "references/experiment-and-learning.md",
    "video-production": "references/video-production-handoff.md",
}

LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")

PLACEHOLDER_PATTERN = re.compile(r"\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX\b|lorem ipsum|\[TODO:", re.IGNORECASE)

# Values that change on the platform's schedule must never be frozen into prose.
VOLATILE_PATTERNS = {
    "aspect_ratio": r"\b\d{1,2}\s?:\s?\d{1,2}\b",
    "pixel_dimensions": r"\b\d{3,4}\s?[x×]\s?\d{3,4}\b",
    "character_limit": r"\b\d+\s*(?:characters|chars|character)\b",
    "percentage": r"\b\d+(?:\.\d+)?\s?%",
    "money": r"[\$€£]\s?\d",
    "count_rule": r"\b\d+\s*(?:conversions|impressions|events|clicks|purchases|days|seconds|ads|creatives)\b",
    "api_version": r"\bv\d{1,2}\.\d+\b",
    "metric_threshold": r"\b(?:CTR|CPA|ROAS|CPM|CPC|frequency)\b[^.\n]{0,20}\b\d",
}

# Tool names, endpoints and shapes that would perform or imply a live account change.
MUTATION_TOKENS = [
    "ads_create_",
    "ads_update_",
    "ads_activate_",
    "ads_boost_",
    "ads_delete",
    "ads_creative_upload",
    "graph.facebook.com",
    "graph-video",
    "POST /act_",
    "curl -X POST",
    "access_token",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def split_frontmatter(text: str) -> tuple[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not match:
        raise AssertionError("SKILL.md has no YAML frontmatter block")
    return match.group(1), match.group(2)


def parse_simple_frontmatter(block: str) -> dict[str, object]:
    """Parse the small subset of YAML the portable frontmatter uses."""
    result: dict[str, object] = {}
    current_key: str | None = None
    for line in block.splitlines():
        if not line.strip():
            continue
        if line.startswith(" ") or line.startswith("\t"):
            if current_key is None:
                raise AssertionError("indented frontmatter line without a parent key: %r" % line)
            nested = result.setdefault(current_key, {})
            if not isinstance(nested, dict):
                raise AssertionError("key %r has both a scalar and nested values" % current_key)
            key, _, value = line.strip().partition(":")
            nested[key.strip()] = value.strip().strip('"')
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise AssertionError("unparseable frontmatter line: %r" % line)
        current_key = key.strip()
        stripped = value.strip()
        result[current_key] = stripped.strip('"') if stripped else {}
    return result


def skill_files() -> list[Path]:
    return [
        path
        for path in sorted(SKILL_ROOT.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    ]


class FrontmatterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.block, self.body = split_frontmatter(read(SKILL_MD))
        self.frontmatter = parse_simple_frontmatter(self.block)

    def test_only_portable_keys_are_used(self):
        keys = set(self.frontmatter)
        self.assertTrue(
            keys <= PORTABLE_FRONTMATTER_KEYS,
            "non-portable frontmatter keys present: %s" % sorted(keys - PORTABLE_FRONTMATTER_KEYS),
        )
        self.assertEqual(keys & FORBIDDEN_FRONTMATTER_KEYS, set())

    def test_no_license_is_declared_before_distribution_terms_are_chosen(self):
        self.assertNotIn("license", self.frontmatter)

    def test_name_matches_directory_and_naming_rules(self):
        name = self.frontmatter["name"]
        self.assertEqual(name, SKILL_ROOT.name)
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)

    def test_description_is_discriminating_and_within_limits(self):
        description = self.frontmatter["description"]
        self.assertIsInstance(description, str)
        self.assertLessEqual(len(description), 1024)
        self.assertNotIn("<", description)
        self.assertNotIn(">", description)
        # The description must carry the read-only boundary so routing never implies execution.
        self.assertIn("read-only", description.lower())
        self.assertIn("meta", description.lower())
        self.assertIn("tiktok", description.lower())

    def test_frontmatter_scalars_are_yaml_safe(self):
        """An unquoted colon-space inside a scalar breaks the YAML parse that packaging relies on."""
        offenders = []
        for line in self.block.splitlines():
            if not line or line.startswith((" ", "\t")):
                continue
            key, _, value = line.partition(":")
            value = value.strip()
            if not value or (value.startswith('"') and value.endswith('"')):
                continue
            if ": " in value:
                offenders.append("%s contains an unquoted colon-space" % key.strip())
        self.assertEqual(offenders, [])

    def test_entrypoint_stays_short(self):
        self.assertLessEqual(len(read(SKILL_MD).splitlines()), 180)


class StructureTests(unittest.TestCase):
    def test_required_files_exist(self):
        missing = sorted(name for name in REQUIRED_FILES if not (SKILL_ROOT / name).is_file())
        self.assertEqual(missing, [])

    def test_no_unexpected_top_level_entries(self):
        allowed = {
            "SKILL.md",
            "README.md",
            "THIRD_PARTY_NOTICES.md",
            "agents",
            "references",
            "scripts",
            "assets",
            "evals",
            "tests",
        }
        actual = {entry.name for entry in SKILL_ROOT.iterdir() if not entry.name.startswith(".")}
        self.assertEqual(actual - allowed, set(), "unexpected top-level entries")

    def test_every_reference_is_linked_from_the_entrypoint(self):
        body = read(SKILL_MD)
        for reference in sorted((SKILL_ROOT / "references").glob("*.md")):
            target = "references/%s" % reference.name
            self.assertIn(target, body, "%s is never linked from SKILL.md" % target)

    def test_internal_links_resolve(self):
        broken: list[str] = []
        for document in [SKILL_MD, *sorted((SKILL_ROOT / "references").glob("*.md"))]:
            for target in LINK_PATTERN.findall(read(document)):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                if not (document.parent / target.split("#", 1)[0]).resolve().exists():
                    broken.append("%s -> %s" % (document.name, target))
        self.assertEqual(broken, [])

    def test_references_do_not_chain_to_other_references(self):
        chains: list[str] = []
        for reference in sorted((SKILL_ROOT / "references").glob("*.md")):
            for target in LINK_PATTERN.findall(read(reference)):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                if target.endswith(".md"):
                    chains.append("%s -> %s" % (reference.name, target))
        self.assertEqual(chains, [], "references must be reached from SKILL.md, not from each other")

    def test_every_mode_routes_to_an_existing_reference(self):
        body = read(SKILL_MD)
        for mode, reference in MODES.items():
            self.assertIn(mode, body, "mode %s is not routable from SKILL.md" % mode)
            self.assertIn(reference, body, "mode %s does not link its reference" % mode)
            self.assertTrue((SKILL_ROOT / reference).is_file())

    def test_skill_ships_no_customer_data_directories(self):
        forbidden = {"context", "learnings", "clients", "brands", "data"}
        present = {entry.name for entry in SKILL_ROOT.iterdir() if entry.is_dir()}
        self.assertEqual(present & forbidden, set())


class ContentSafetyTests(unittest.TestCase):
    def test_public_skill_artifacts_contain_no_workspace_or_customer_identifiers(self):
        # Split the canaries so the public test itself does not publish the identifiers it rejects.
        forbidden = tuple("".join(parts) for parts in (
            ("/", "users", "/"),
            ("har", "melek"),
            ("grand", "mix"),
            ("silver", "istic"),
            ("the", "swaf"),
            ("bsk", "tr"),
            ("ad", "secute"),
        ))
        offenders = []
        for path in skill_files():
            if "tests" in path.parts or path.suffix not in {".md", ".json", ".yaml", ".py"}:
                continue
            text = read(path).casefold()
            for token in forbidden:
                if token in text:
                    offenders.append("%s contains %r" % (path.relative_to(SKILL_ROOT), token))
        self.assertEqual(offenders, [])

    def test_no_unresolved_placeholders(self):
        offenders = []
        for path in skill_files():
            if path.suffix not in {".md", ".json", ".yaml", ".py"}:
                continue
            if path.name.startswith("test_"):
                continue
            for number, line in enumerate(read(path).splitlines(), 1):
                if PLACEHOLDER_PATTERN.search(line):
                    offenders.append("%s:%d" % (path.relative_to(SKILL_ROOT), number))
        self.assertEqual(offenders, [])

    def test_volatile_platform_values_are_not_frozen_into_prose(self):
        offenders = []
        documents = [SKILL_MD, *sorted((SKILL_ROOT / "references").glob("*.md")), SKILL_ROOT / "THIRD_PARTY_NOTICES.md"]
        for document in documents:
            text = read(document)
            for label, pattern in VOLATILE_PATTERNS.items():
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    offenders.append("%s: %s: %r" % (document.name, label, match.group(0)))
        self.assertEqual(offenders, [], "platform values must be verified at runtime, not embedded")

    def test_no_live_mutation_instructions_or_tools(self):
        offenders = []
        for path in skill_files():
            if path.suffix not in {".md", ".json", ".yaml", ".py"}:
                continue
            if path.name == "test_skill_contract.py":
                continue
            text = read(path)
            for token in MUTATION_TOKENS:
                if token.lower() in text.lower():
                    offenders.append("%s contains %r" % (path.relative_to(SKILL_ROOT), token))
        self.assertEqual(offenders, [])

    def test_execution_boundary_is_stated_in_the_entrypoint(self):
        body = read(SKILL_MD).lower()
        self.assertIn("execution boundary", body)
        self.assertIn("read-only", body)
        self.assertIn("authorized", body)

    def test_tier_c_cannot_block_is_enforced_in_qa_guidance(self):
        qa = read(SKILL_ROOT / "references/asset-and-policy-qa.md").lower()
        self.assertIn("tier c alone can never block", qa)

    def test_evidence_states_are_defined_once_in_the_policy(self):
        policy = read(SKILL_ROOT / "references/evidence-policy.md")
        for state in ("verified_fact", "inference", "assumption", "unknown"):
            self.assertIn(state, policy)


if __name__ == "__main__":
    unittest.main()
