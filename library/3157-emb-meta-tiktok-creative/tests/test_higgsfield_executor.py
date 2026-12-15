"""The single execution path: argv derived from the package, never supplied beside it.

Nothing here calls the provider. Every test drives a fake runner, so the assertions are about
which argument vector would have been executed and under what preconditions, not about output.
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = SKILL_ROOT / "evals" / "fixtures"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import higgsfield_executor as executor  # noqa: E402
import generation_gate  # noqa: E402
from generation_gate import build_handoff  # noqa: E402
from validate_payload import canonical_settings, settings_digest
from validate_payload import SCHEMA_DIR, canonical_package_hash, request_digest, validate_payload  # noqa: E402


class Completed:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


class Runner:
    """Stands in for the provider so no job is ever created."""

    def __init__(self, version="higgsfield 1.1.23 (abc) built 2026-08-08T19:50:15Z"):
        self.calls: list[list[str]] = []
        self.version = version

    def version_runner(self, argv):
        self.calls.append(list(argv))
        return Completed(0, self.version)

    def runner(self, argv):
        self.calls.append(list(argv))
        if len(argv) > 2 and argv[2] == "cost":
            return Completed(0, json.dumps({"credits": 1, "credits_exact": 1}))
        return Completed(0, json.dumps({"job_id": "synthetic-job"}))


class ExecutorCase(unittest.TestCase):
    def package(self) -> dict:
        """The synthetic fixture retargeted at this provider; the executor is provider-specific."""
        package = json.loads(
            (FIXTURES / "contract_production_package_valid.json").read_text(encoding="utf-8"))
        package["adapter"]["platform"] = executor.PROVIDER_EXECUTABLE
        return self.reseal(package)

    def reseal(self, package: dict) -> dict:
        hold = (package.get("action_complexity") or {}).get("proof_hold")
        if isinstance(hold, dict) and hold.get("scoped_settings_sha256") is not None:
            hold["scoped_settings"] = canonical_settings((package.get("adapter") or {}).get("settings"))
            hold["scoped_settings_sha256"] = settings_digest(
                (package.get("adapter") or {}).get("settings"))
        package["exact_client_request"]["argv"] = executor.build_argv(package)
        package["exact_client_request"]["request_digest"] = request_digest(
            package["exact_client_request"]["argv"])
        package["execution_approval"]["package_hash"] = canonical_package_hash(package)
        return package

    def run_execute(self, package, handoff=None, runner=None, ledger=None):
        runner = runner or Runner()
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(
                generation_gate, "LEDGER_DIR", ledger or Path(directory) / "ledger"
            ):
                return executor.execute(
                    package, handoff if handoff is not None else build_handoff(package),
                    runner=runner.runner, version_runner=runner.version_runner), runner


class PreviewTests(ExecutorCase):
    def test_preview_refuses_a_package_for_another_provider(self):
        package = self.package()
        package["adapter"]["platform"] = "another-provider"
        package["execution_approval"]["package_hash"] = canonical_package_hash(package)
        with self.assertRaisesRegex(executor.GateFailure, "only accepts platform"):
            executor.preview(package)

    def test_preview_renders_the_argv_the_package_records(self):
        result = executor.preview(self.package())
        self.assertEqual(result["argv"], self.package()["exact_client_request"]["argv"])
        self.assertEqual(result["request_digest"], request_digest(result["argv"]))
        self.assertFalse(result["shell"])
        self.assertEqual(result["network_calls"], 0)
        self.assertFalse(result["reserved"])

    def test_preview_reserves_nothing(self):
        package = self.package()
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger"
            executor.preview(package)
            self.assertFalse(ledger.exists())

    def test_a_package_whose_recorded_argv_diverges_is_refused(self):
        """The manual-command divergence: a reviewed command that is not the runnable one."""
        package = self.package()
        package["exact_client_request"]["argv"] = [
            "higgsfield", "generate", "create", "some_other_model", "--prompt", "something else"]
        package["exact_client_request"]["request_digest"] = request_digest(
            package["exact_client_request"]["argv"])
        package["execution_approval"]["package_hash"] = canonical_package_hash(package)
        with self.assertRaisesRegex(executor.GateFailure, "diverged"):
            executor.preview(package)

    def test_the_prompt_in_argv_is_the_reviewed_rendered_prompt(self):
        package = self.package()
        argv = executor.build_argv(package)
        self.assertIn("--prompt", argv)
        self.assertEqual(argv[argv.index("--prompt") + 1],
                         package["generation_prompt"]["rendered_prompt"])

    def test_the_model_in_argv_is_the_approved_model(self):
        package = self.package()
        argv = executor.build_argv(package)
        self.assertEqual(argv[3], package["adapter"]["model_choice"]["model_name"])

    def test_a_flag_shaped_or_path_shaped_model_is_refused(self):
        for model in ("--prompt", "../model", "marketing studio video", "ModelName"):
            with self.subTest(model=model):
                package = self.package()
                package["adapter"]["model_choice"]["model_name"] = model
                with self.assertRaisesRegex(executor.ArgvError, "job-type token"):
                    executor.build_argv(package)


class ArgvDerivationTests(ExecutorCase):
    def test_changing_the_prompt_changes_the_argv_and_the_hash(self):
        package = self.package()
        before_argv, before_hash = executor.build_argv(package), canonical_package_hash(package)
        package["generation_prompt"]["rendered_prompt"] += " one more beat"
        self.assertNotEqual(executor.build_argv(package), before_argv)
        self.assertNotEqual(canonical_package_hash(package), before_hash)

    def test_a_structured_parameter_travels_as_one_json_argument(self):
        package = self.package()
        package["adapter"]["settings"]["provider_parameters"].append({
            "name": "avatars", "value": [{"id": "AV1", "role": "presenter"}],
            "value_type": "array",
            "cli": {"flag": "--avatars", "encoding": "json_literal", "note": None}, "note": None})
        package["exact_client_request"]["runtime_parameters"] = copy.deepcopy(
            package["adapter"]["settings"]["provider_parameters"])
        argv = executor.build_argv(package)
        token = argv[argv.index("--avatars") + 1]
        self.assertEqual(json.loads(token), [{"id": "AV1", "role": "presenter"}])
        self.assertEqual(len([t for t in argv if t == "--avatars"]), 1)

    def test_pinned_marketing_studio_parameter_types(self):
        """The pinned v1.1.23 catalogue, not the stale 0.2.1 observation this replaces.

        Source: MODELS.md at tag v1.1.23, marketing_studio_video. The list-valued fields are
        arrays; the reference fields are UUID scalars, not objects. The earlier `*_id: object`
        reading came from an older binary and is not evidence about the pinned surface.
        `medias` is deliberately absent: the pinned catalogue lists it for a different model,
        not for marketing_studio_video, and an unlisted flag must not be written as verified.
        """
        package = self.package()
        package["adapter"]["model_choice"]["model_name"] = "marketing_studio_video"
        arrays = ("avatars", "avatar_ids", "product_ids", "web_product_ids")
        uuid_scalars = ("hook_id", "setting_id", "ad_reference_id")
        parameters = []
        for name in arrays:
            parameters.append({
                "name": name, "value": ["8f14e45f-ceea-4e0a-9c2b-1a2b3c4d5e6f"],
                "value_type": "array",
                "cli": {"flag": "--%s" % name, "encoding": "json_literal", "note": None},
                "note": None})
        for name in uuid_scalars:
            parameters.append({
                "name": name, "value": "8f14e45f-ceea-4e0a-9c2b-1a2b3c4d5e6f",
                "value_type": "string",
                "cli": {"flag": "--%s" % name, "encoding": "scalar", "note": None},
                "note": None})
        package["adapter"]["settings"]["provider_parameters"] = copy.deepcopy(parameters)
        package["exact_client_request"]["runtime_parameters"] = copy.deepcopy(parameters)
        argv = executor.build_argv(package)
        for name in arrays:
            token = argv[argv.index("--%s" % name) + 1]
            self.assertIsInstance(json.loads(token), list)
        for name in uuid_scalars:
            token = argv[argv.index("--%s" % name) + 1]
            self.assertRegex(token,
                             r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
            self.assertFalse(token.startswith("{"), "a reference id is a scalar, not an object")

    def test_a_repeated_structured_parameter_is_refused(self):
        """Repetition flattens an array into ambiguous tokens; json encodings do not."""
        package = self.package()
        row = {"name": "product_ids", "value": ["p1", "p2"], "value_type": "array",
               "cli": {"flag": "--product_ids", "encoding": "repeated", "note": None}, "note": None}
        package["adapter"]["settings"]["provider_parameters"].append(row)
        package["exact_client_request"]["runtime_parameters"].append(copy.deepcopy(row))
        with self.assertRaises(executor.ArgvError):
            executor.build_argv(package)


    def test_a_null_parameter_is_omitted_entirely(self):
        package = self.package()
        package["adapter"]["settings"]["provider_parameters"].append({
            "name": "hook_id", "value": None, "value_type": "null",
            "cli": {"flag": "--hook_id", "encoding": "omit_when_null", "note": None}, "note": None})
        package["exact_client_request"]["runtime_parameters"] = copy.deepcopy(
            package["adapter"]["settings"]["provider_parameters"])
        self.assertNotIn("--hook_id", executor.build_argv(package))

    def test_a_value_containing_shell_metacharacters_stays_one_argument(self):
        package = self.package()
        payload = '{"x": "; rm -rf /"}'
        package["adapter"]["settings"]["provider_parameters"].append({
            "name": "mode", "value": payload, "value_type": "string",
            "cli": {"flag": "--mode", "encoding": "scalar", "note": None}, "note": None})
        package["exact_client_request"]["runtime_parameters"] = copy.deepcopy(
            package["adapter"]["settings"]["provider_parameters"])
        argv = executor.build_argv(package)
        self.assertIn(payload, argv)
        self.assertEqual(argv.count(payload), 1)

    def test_argv_is_a_list_of_separate_tokens_never_a_shell_string(self):
        argv = executor.build_argv(self.package())
        self.assertIsInstance(argv, list)
        self.assertTrue(all(isinstance(token, str) for token in argv))

    def test_a_local_media_path_is_refused_for_commercial_execution(self):
        package = self.package()
        package["exact_client_request"]["serialized_media_roles"][0]["provider_asset_id"] = "./local/file.png"
        with self.assertRaisesRegex(executor.ArgvError, "immutable provider-side id"):
            executor.build_argv(package)

    def test_an_unknown_encoding_is_a_hard_failure(self):
        with self.assertRaisesRegex(executor.ArgvError, "unknown CLI encoding"):
            executor.encode_parameter(
                {"name": "x", "value": 1, "cli": {"flag": "--x", "encoding": "shell_string"}})


class ExecutionTests(ExecutorCase):
    def test_execute_runs_exactly_the_previewed_argv_without_a_shell(self):
        package = self.package()
        result, runner = self.run_execute(package)
        submitted = runner.calls[-1]
        self.assertEqual(submitted[1:], package["exact_client_request"]["argv"][1:])
        self.assertEqual(result["request_digest"], request_digest(package["exact_client_request"]["argv"]))
        self.assertFalse(result["retry_permitted"])
        self.assertEqual(result["remaining_credit_consuming_jobs"], 0)

    def test_cost_preflight_uses_the_same_payload_and_runs_before_create(self):
        package = self.package()
        result, runner = self.run_execute(package)
        cost, create = runner.calls[-2:]
        self.assertEqual(cost, executor.build_cost_preflight_argv(create))
        self.assertEqual(cost[3:-1], create[3:-2])
        self.assertEqual(cost[2], "cost")
        self.assertEqual(create[2], "create")
        self.assertTrue(result["cost_preflight"]["ok"])

    def test_a_failed_cost_preflight_neither_reserves_nor_creates(self):
        package = self.package()

        class RejectingCost(Runner):
            def runner(self, argv):
                self.calls.append(list(argv))
                if argv[2] == "cost":
                    return Completed(1, "", "avatars: Input should be a valid list")
                return Completed(0, json.dumps({"job_id": "must-not-run"}))

        runner = RejectingCost()
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger"
            with mock.patch.object(generation_gate, "LEDGER_DIR", ledger):
                with self.assertRaisesRegex(executor.GateFailure, "before reservation"):
                    executor.execute(package, build_handoff(package), runner=runner.runner,
                                     version_runner=runner.version_runner)
            self.assertFalse(ledger.exists())
        self.assertEqual([row[2] for row in runner.calls if len(row) > 2], ["cost"])

    def test_a_cost_above_the_approved_maximum_neither_reserves_nor_creates(self):
        package = self.package()

        class ExpensiveCost(Runner):
            def runner(self, argv):
                self.calls.append(list(argv))
                if argv[2] == "cost":
                    return Completed(0, json.dumps({"credits": 121, "credits_exact": 121}))
                return Completed(0, json.dumps({"job_id": "must-not-run"}))

        runner = ExpensiveCost()
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger"
            with mock.patch.object(generation_gate, "LEDGER_DIR", ledger):
                with self.assertRaisesRegex(executor.GateFailure, "exceeds the approved maximum"):
                    executor.execute(package, build_handoff(package), runner=runner.runner,
                                     version_runner=runner.version_runner)
            self.assertFalse(ledger.exists())
        self.assertEqual([row[2] for row in runner.calls if len(row) > 2], ["cost"])

    def test_an_unparseable_cost_result_neither_reserves_nor_creates(self):
        package = self.package()

        class BadJsonCost(Runner):
            def runner(self, argv):
                self.calls.append(list(argv))
                return Completed(0, "not-json")

        runner = BadJsonCost()
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger"
            with mock.patch.object(generation_gate, "LEDGER_DIR", ledger):
                with self.assertRaisesRegex(executor.GateFailure, "valid JSON"):
                    executor.execute(package, build_handoff(package), runner=runner.runner,
                                     version_runner=runner.version_runner)
            self.assertFalse(ledger.exists())

    def test_execute_refuses_a_receipt_that_does_not_match(self):
        package = self.package()
        handoff = build_handoff(package)
        handoff["execution_approval"]["approved_by"] = "someone else"
        with self.assertRaisesRegex(executor.GateFailure, "failed verification"):
            self.run_execute(package, handoff=handoff)

    def test_execute_refuses_an_older_provider_cli(self):
        package = self.package()
        runner = Runner(version="higgsfield 0.2.1 (abc) built 2026-06-13T18:17:27Z")
        with self.assertRaisesRegex(executor.GateFailure, "is not the pinned"):
            self.run_execute(package, runner=runner)

    def test_execute_refuses_an_unreviewed_newer_provider_cli(self):
        package = self.package()
        runner = Runner(version="higgsfield 1.2.0 (future) built 2026-09-01T00:00:00Z")
        with self.assertRaisesRegex(executor.GateFailure, "is not the pinned"):
            self.run_execute(package, runner=runner)

    def test_the_version_gate_runs_before_anything_is_reserved(self):
        package = self.package()
        runner = Runner(version="higgsfield 0.2.1 (abc) built 2026-06-13")
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger"
            with mock.patch.object(generation_gate, "LEDGER_DIR", ledger):
                with self.assertRaises(executor.GateFailure):
                    executor.execute(package, build_handoff(package), runner=runner.runner,
                                     version_runner=runner.version_runner)
            self.assertFalse(ledger.exists())

    def test_a_second_execution_of_the_same_package_is_refused(self):
        package = self.package()
        runner = Runner()
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger"
            with mock.patch.object(generation_gate, "LEDGER_DIR", ledger):
                executor.execute(package, build_handoff(package), runner=runner.runner,
                                 version_runner=runner.version_runner)
                with self.assertRaisesRegex(ValueError, "already reserved"):
                    executor.execute(package, build_handoff(package), runner=runner.runner,
                                     version_runner=runner.version_runner)

    def test_the_cli_exposes_no_override_for_prompt_model_params_or_ledger(self):
        parser = executor.build_parser()
        for forbidden in ("--prompt", "--model", "--param", "--media", "--ledger-dir", "--argv"):
            with self.subTest(flag=forbidden):
                with self.assertRaises(SystemExit):
                    parser.parse_args(["execute", "--package", "p.json", "--receipt", "r.json",
                                       forbidden, "x"])

    def test_the_python_api_exposes_no_ledger_override(self):
        import inspect

        self.assertNotIn("ledger_dir", inspect.signature(executor.execute).parameters)
        self.assertNotIn("ledger_dir", inspect.signature(generation_gate.reserve_once).parameters)

    def test_the_executor_never_passes_shell_true(self):
        source = (SKILL_ROOT / "scripts" / "higgsfield_executor.py").read_text(encoding="utf-8")
        self.assertNotIn("shell=True", source)
        self.assertGreaterEqual(source.count("shell=False"), 2)
        self.assertNotIn("os.system", source)

    def test_the_emb_skill_itself_never_invokes_the_executor(self):
        """EMB stays prepare-only; the consumer skill is what runs this."""
        for name in ("SKILL.md",):
            text = (SKILL_ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("higgsfield_executor.py execute", text)


class FlagInjectionTests(ExecutorCase):
    """A provider parameter may emit its own flag and nothing else."""

    def param(self, package, name, value, flag, encoding="scalar", value_type="string"):
        row = {"name": name, "value": value, "value_type": value_type,
               "cli": {"flag": flag, "encoding": encoding, "note": None}, "note": None}
        package["adapter"]["settings"]["provider_parameters"].append(row)
        package["exact_client_request"]["runtime_parameters"].append(copy.deepcopy(row))
        return package

    def test_a_reserved_flag_cannot_be_emitted_by_a_parameter(self):
        for name, flag in (("prompt", "--prompt"), ("model", "--model"), ("wait", "--wait"),
                           ("wait_timeout", "--wait_timeout"), ("wait_interval", "--wait_interval"),
                           ("json", "--json"), ("no_color", "--no_color")):
            with self.subTest(flag=flag):
                package = self.param(self.package(), name, "x", flag)
                with self.assertRaisesRegex(executor.ArgvError, "reserved by the command shape"):
                    executor.build_argv(package)

    def test_a_media_flag_cannot_be_emitted_by_a_parameter(self):
        for flag in ("--image", "--image-references", "--image_references",
                     "--video", "--video-references", "--video_references",
                     "--audio", "--audio-references", "--audio_references",
                     "--start-image", "--start_image", "--end-image", "--end_image"):
            with self.subTest(flag=flag):
                package = self.param(self.package(), flag.lstrip("-").replace("-", "_"),
                                     "5c7f0c8e-1c4c-4a2b-9f3a-0d1e2f3a4b5c", flag)
                with self.assertRaisesRegex(executor.ArgvError, "media input"):
                    executor.build_argv(package)

    def test_a_parameter_may_not_emit_someone_elses_flag(self):
        package = self.param(self.package(), "mode", "ugc", "--resolution")
        with self.assertRaisesRegex(executor.ArgvError, "may only emit its own flag"):
            executor.build_argv(package)

    def test_a_malformed_flag_is_refused(self):
        for flag in ("-m", "--Mode", "--", "mode", "--mode;rm", "--mode value"):
            with self.subTest(flag=flag):
                package = self.param(self.package(), "mode", "ugc", flag)
                with self.assertRaisesRegex(executor.ArgvError, "not a well-formed long option"):
                    executor.build_argv(package)

    def test_a_scalar_string_cannot_begin_with_an_at_sign(self):
        package = self.param(self.package(), "mode", "@/etc/passwd", "--mode")
        with self.assertRaisesRegex(executor.ArgvError, "reads as a file reference"):
            executor.build_argv(package)

    def test_a_scalar_string_cannot_look_like_another_flag(self):
        package = self.param(self.package(), "mode", "--json", "--mode")
        with self.assertRaisesRegex(executor.ArgvError, "parsed as another flag"):
            executor.build_argv(package)

    def test_the_repeated_encoding_is_refused_outright(self):
        """Every structured value has an unambiguous encoding, so repetition is never needed."""
        package = self.param(self.package(), "tags", ["a", "b"], "--tags",
                             encoding="repeated", value_type="array")
        with self.assertRaises(executor.ArgvError):
            executor.build_argv(package)


    def test_the_terminal_flags_are_always_last(self):
        argv = executor.build_argv(self.package())
        self.assertEqual(argv[-2:], ["--wait", "--json"])
        self.assertEqual(argv.count("--wait"), 1)
        self.assertEqual(argv.count("--json"), 1)


class MediaRoleTests(ExecutorCase):
    def role(self, package, **changes):
        package["exact_client_request"]["serialized_media_roles"][0].update(changes)
        return package

    def test_an_asset_id_must_be_a_uuid(self):
        for bad in ("hf-asset-r1", "12345", "not-a-uuid", ""):
            with self.subTest(asset=bad):
                with self.assertRaises(executor.ArgvError):
                    executor.build_argv(self.role(self.package(), provider_asset_id=bad))

    def test_an_asset_id_may_not_begin_with_a_dash(self):
        with self.assertRaisesRegex(executor.ArgvError, "may not begin with a dash"):
            executor.build_argv(self.role(self.package(), provider_asset_id="--prompt"))

    def test_a_path_shaped_asset_id_is_refused(self):
        for bad in ("./local.png", "/abs/path.png", "dir/file.png", "..\\win.png"):
            with self.subTest(asset=bad):
                with self.assertRaises(executor.ArgvError):
                    executor.build_argv(self.role(self.package(), provider_asset_id=bad))

    def test_only_documented_media_flags_are_accepted(self):
        with self.assertRaisesRegex(executor.ArgvError, "not a documented media input"):
            executor.build_argv(self.role(self.package(), flag="--attachment"))

    def test_the_media_role_must_match_its_flag(self):
        package = self.role(self.package(), provider_role="start_image",
                            flag="--image-references")
        with self.assertRaisesRegex(executor.ArgvError, "cannot be serialized"):
            executor.build_argv(package)

    def test_the_shipped_fixture_uses_uuid_asset_ids(self):
        package = self.package()
        for row in package["exact_client_request"]["serialized_media_roles"]:
            self.assertRegex(row["provider_asset_id"],
                             r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


class JsonFileTests(ExecutorCase):
    def with_json_file(self, value=None):
        package = self.package()
        row = {"name": "items", "value": value if value is not None else [{"clip": 1}, {"clip": 2}],
               "value_type": "array",
               "cli": {"flag": "--items", "encoding": "json_file", "note": None}, "note": None}
        package["adapter"]["settings"]["provider_parameters"].append(row)
        package["exact_client_request"]["runtime_parameters"].append(copy.deepcopy(row))
        return self.reseal(package)

    def test_the_logical_argv_carries_a_placeholder_not_a_path(self):
        package = self.with_json_file()
        argv = executor.build_argv(package)
        token = argv[argv.index("--items") + 1]
        self.assertTrue(token.startswith("@@json_file:"))
        self.assertNotIn("/", token)

    def test_the_digest_does_not_depend_on_a_temporary_path(self):
        package = self.with_json_file()
        first = request_digest(executor.build_argv(package))
        second = request_digest(executor.build_argv(package))
        self.assertEqual(first, second)
        self.assertEqual(first, package["exact_client_request"]["request_digest"])

    def test_preview_publishes_a_content_manifest_without_paths(self):
        package = self.with_json_file()
        manifest = executor.preview(package)["json_file_manifest"]
        self.assertEqual([row["name"] for row in manifest], ["items"])
        self.assertRegex(manifest[0]["sha256"], r"^[0-9a-f]{64}$")
        self.assertNotIn("path", json.dumps(manifest))

    def test_execution_writes_the_exact_canonical_content_at_0600(self):
        package = self.with_json_file()
        seen = {}

        def runner(argv):
            token = argv[argv.index("--items") + 1]
            path = Path(token[1:])
            seen.setdefault("paths", []).append(path)
            seen["token"] = token
            seen["exists"] = path.exists()
            seen["mode"] = path.stat().st_mode & 0o777
            seen["content"] = path.read_text(encoding="utf-8")
            seen["dir_mode"] = path.parent.stat().st_mode & 0o777
            seen["path"] = path
            if argv[2] == "cost":
                return Completed(0, json.dumps({"credits": 1, "credits_exact": 1}))
            return Completed(0, "{}")

        version = Runner()
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(generation_gate, "LEDGER_DIR", Path(directory) / "ledger"):
                executor.execute(package, build_handoff(package), runner=runner,
                                 version_runner=version.version_runner)
        self.assertTrue(seen["token"].startswith("@/"))
        self.assertTrue(seen["exists"], "the file must exist while the provider runs")
        self.assertEqual(seen["mode"], 0o600)
        self.assertEqual(seen["dir_mode"], 0o700)
        self.assertEqual(json.loads(seen["content"]), [{"clip": 1}, {"clip": 2}])
        self.assertEqual(seen["content"], executor.canonical_json([{"clip": 1}, {"clip": 2}]))
        self.assertEqual(len(seen["paths"]), 2, "cost and create must both see the structured value")
        self.assertEqual(seen["paths"][0], seen["paths"][1])
        self.assertFalse(seen["path"].exists(), "the file must be removed afterwards")
        self.assertFalse(seen["path"].parent.exists())

    def test_the_temp_file_name_is_not_derived_from_the_parameter_name(self):
        package = self.package()
        row = {"name": "../../escape", "value": [1], "value_type": "array",
               "cli": {"flag": "--escape", "encoding": "json_file", "note": None}, "note": None}
        package["adapter"]["settings"]["provider_parameters"].append(row)
        package["exact_client_request"]["runtime_parameters"].append(copy.deepcopy(row))
        with self.assertRaises(executor.ArgvError):
            executor.build_argv(package)

    def test_cleanup_happens_even_when_the_provider_fails(self):
        package = self.with_json_file()
        captured = {}

        def runner(argv):
            if argv[2] == "cost":
                return Completed(0, json.dumps({"credits": 1, "credits_exact": 1}))
            captured["path"] = Path(argv[argv.index("--items") + 1][1:])
            return Completed(1, "", "provider refused")

        version = Runner()
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(generation_gate, "LEDGER_DIR", Path(directory) / "ledger"):
                result = executor.execute(package, build_handoff(package), runner=runner,
                                          version_runner=version.version_runner)
        self.assertFalse(result["ok"])
        self.assertFalse(captured["path"].exists())
        self.assertFalse(captured["path"].parent.exists())

    def test_an_orphan_placeholder_fails_closed(self):
        package = self.with_json_file()
        argv = list(package["exact_client_request"]["argv"])
        argv.extend(["--other", "@@json_file:nobody"])
        with self.assertRaisesRegex(executor.GateFailure, "no matching parameter value"):
            with executor.materialised_argv(package, argv):
                pass

    def test_a_duplicate_placeholder_fails_closed(self):
        package = self.with_json_file()
        argv = list(package["exact_client_request"]["argv"])
        argv.extend(["--items", "@@json_file:items"])
        with self.assertRaisesRegex(executor.GateFailure, "more than once"):
            with executor.materialised_argv(package, argv):
                pass

    def test_a_value_with_no_placeholder_fails_closed(self):
        package = self.with_json_file()
        argv = [t for t in package["exact_client_request"]["argv"]
                if not t.startswith("@@json_file:") and t != "--items"]
        with self.assertRaisesRegex(executor.GateFailure, "no placeholder reached the command"):
            with executor.materialised_argv(package, argv):
                pass


class PinnedVersionTests(ExecutorCase):
    """The declared surface, the contract pin and the binary must be the same version."""

    def declared(self, package, value):
        package["exact_client_request"]["cli_version"] = value
        return package

    def test_a_package_declaring_the_old_path_cli_fails_validation(self):
        package = self.declared(self.package(), "0.2.1")
        result = validate_payload(package, "production-package", SCHEMA_DIR)
        self.assertFalse(result["ok"])
        self.assertIn("cli_version", json.dumps(result["errors"]))

    def test_a_package_declaring_the_old_path_cli_fails_preview(self):
        package = self.declared(self.package(), "0.2.1")
        with self.assertRaises((executor.GateFailure, ValueError)):
            executor.preview(package)

    def test_a_missing_or_malformed_declaration_fails(self):
        for value in (None, "", "1.1", "v1.1.23", "latest"):
            with self.subTest(value=value):
                package = self.declared(self.package(), value)
                self.assertFalse(validate_payload(package, "production-package", SCHEMA_DIR)["ok"])

    def test_an_absent_declaration_fails_structurally(self):
        package = self.package()
        package["exact_client_request"].pop("cli_version")
        result = validate_payload(package, "production-package", SCHEMA_DIR)
        self.assertFalse(result["ok"])
        self.assertTrue(any(e["keyword"] == "required" for e in result["errors"]))

    def test_declared_pin_with_an_old_binary_stops_before_cost_and_reservation(self):
        package = self.package()
        runner = Runner(version="higgsfield 0.2.1 (abc) built 2026-06-13T18:17:27Z")
        with self.assertRaises(executor.GateFailure):
            self.run_execute(package, runner=runner)
        self.assertFalse(any("cost" in call for call in runner.calls))
        self.assertFalse(any("create" in call for call in runner.calls))

    def test_an_old_declaration_never_reaches_the_binary_at_all(self):
        package = self.declared(self.package(), "0.2.1")
        runner = Runner()
        with self.assertRaises((executor.GateFailure, ValueError)):
            self.run_execute(package, runner=runner)
        self.assertEqual(runner.calls, [])

    def test_a_declaration_that_disagrees_with_the_binary_is_refused(self):
        """Both are recent; they are still two different command surfaces."""
        self.assertNotEqual(executor.HIGGSFIELD_PINNED_CLI_VERSION, "1.1.24")
        version = executor.check_cli_version
        with self.assertRaises(executor.GateFailure):
            version(Runner("higgsfield 1.1.23 (a) built x").version_runner,
                    executable="/fake/higgsfield", declared="1.1.24")

    def test_a_four_component_binary_version_is_not_the_exact_pin(self):
        """Do not silently truncate 1.1.23.4 to the approved 1.1.23 surface."""
        with self.assertRaises(executor.GateFailure):
            executor.check_cli_version(
                Runner("higgsfield 1.1.23.4 (a) built x").version_runner,
                executable="/fake/higgsfield", declared="1.1.23")

    def test_the_pin_has_one_source_shared_with_the_contract(self):
        from validate_payload import HIGGSFIELD_PINNED_CLI_VERSION, PLATFORM_CLI_PINS

        self.assertEqual(executor.HIGGSFIELD_PINNED_CLI_VERSION, HIGGSFIELD_PINNED_CLI_VERSION)
        self.assertEqual(PLATFORM_CLI_PINS["higgsfield"], HIGGSFIELD_PINNED_CLI_VERSION)
        source = (SKILL_ROOT / "scripts" / "higgsfield_executor.py").read_text(encoding="utf-8")
        self.assertNotIn('"1.1.23"', source, "the executor must not keep its own copy of the pin")
        self.assertNotIn("'1.1.23'", source)
        self.assertNotIn("SUPPORTED_CLI_VERSION", source)
        self.assertNotIn("(1, 1, 23)", source, "no tuple copy of the pin either")
        self.assertFalse(hasattr(executor, "SUPPORTED_CLI_VERSION"))

    def test_a_non_higgsfield_platform_is_not_held_to_this_pin(self):
        """Provider-neutral: another platform declares its own surface."""
        package = self.package()
        package["adapter"]["platform"] = "synthetic-video-provider"
        package["exact_client_request"]["cli_version"] = "3.4.5"
        package = self.reseal(package)
        result = validate_payload(package, "production-package", SCHEMA_DIR)
        self.assertNotIn("cli_version", json.dumps(result["errors"]))

    def test_preview_publishes_the_declared_cli_version(self):
        package = self.package()
        rendered = executor.preview(package)
        self.assertIn("cli_version", rendered)
        self.assertEqual(rendered["cli_version"],
                         package["exact_client_request"]["cli_version"])
        self.assertIsNotNone(rendered["cli_version"])

    def test_execute_passes_the_declared_version_into_the_binary_check(self):
        """Defence in depth: the comparison must receive a value, not None."""
        package = self.package()
        seen = {}
        real = executor.check_cli_version

        def spy(runner=None, executable=None, declared=None):
            seen["declared"] = declared
            return real(runner, executable, declared)

        runner = Runner()
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(generation_gate, "LEDGER_DIR", Path(directory) / "ledger"), \
                    mock.patch.object(executor, "check_cli_version", spy):
                executor.execute(package, build_handoff(package), runner=runner.runner,
                                 version_runner=runner.version_runner)
        self.assertEqual(seen["declared"], package["exact_client_request"]["cli_version"])

    def test_preview_alone_rejects_a_wrong_declaration_without_the_validator(self):
        """The executor must not rely on the validator having run first."""
        package = self.package()
        package["exact_client_request"]["cli_version"] = "0.2.1"
        with self.assertRaisesRegex(executor.GateFailure, "not interchangeable"):
            with mock.patch.object(executor, "validate_payload",
                                   lambda *a, **k: {"ok": True, "errors": []}):
                executor.preview(package)

    def test_the_summary_shows_the_declared_cli_version(self):
        from generation_gate import candidate_summary

        summary = candidate_summary(self.package())
        self.assertEqual(summary["exact_client_request"]["cli_version"],
                         executor.HIGGSFIELD_PINNED_CLI_VERSION)

    def test_the_declared_version_is_inside_the_approval_hash(self):
        package = self.package()
        before = canonical_package_hash(package)
        package["exact_client_request"]["cli_version"] = "9.9.9"
        self.assertNotEqual(canonical_package_hash(package), before)


class CostAdjustmentTests(ExecutorCase):
    """A declared coercion is the provider saying the approved request is not the request."""

    def run_with_cost(self, cost_payload):
        """Record reservation state *inside* the temp context, and spy on reserve_once itself.

        The earlier version returned a Path out of a TemporaryDirectory and asserted
        `exists()` after the context had been torn down, so a real reservation would still
        have looked absent. That test could not fail. This one watches the call.
        """
        package = self.package()
        runner = Runner()
        original = runner.runner
        reservations: list[tuple] = []

        def fake(argv):
            if "cost" in argv:
                runner.calls.append(list(argv))
                return Completed(0, json.dumps(cost_payload))
            return original(argv)

        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger"
            real_reserve = executor.reserve_once

            def spy(*args, **kwargs):
                reservations.append((args, kwargs))
                return real_reserve(*args, **kwargs)

            with mock.patch.object(generation_gate, "LEDGER_DIR", ledger), \
                    mock.patch.object(executor, "reserve_once", spy):
                try:
                    result = executor.execute(
                        package, build_handoff(package), runner=fake,
                        version_runner=runner.version_runner)
                except executor.GateFailure as exc:
                    result = exc
                # Captured before the temp directory is removed, so a real reservation
                # cannot disappear along with it.
                observed = {
                    "reserve_called": bool(reservations),
                    "ledger_dir_exists": ledger.exists(),
                    "reservation_files": sorted(p.name for p in ledger.glob("*")) if ledger.exists() else [],
                }
        return result, runner, observed

    def assert_stopped(self, outcome):
        result, runner, observed = outcome
        self.assertIsInstance(result, executor.GateFailure)
        self.assertFalse(observed["reserve_called"],
                         "reserve_once must not be called once an adjustment is declared")
        self.assertEqual(observed["reservation_files"], [],
                         "no reservation file may exist after a declared adjustment")
        self.assertFalse(any("create" in call for call in runner.calls),
                         "no create call may follow a declared adjustment")
        return str(result)

    def test_the_reservation_spy_can_actually_observe_a_reservation(self):
        """Guards the guard: on the valid path the same observer must see the call."""
        result, runner, observed = self.run_with_cost({"credits": 1, "adjustments": {}})
        self.assertNotIsInstance(result, executor.GateFailure)
        self.assertTrue(observed["reserve_called"], "the spy must see a real reservation")
        self.assertEqual(len(observed["reservation_files"]), 1)
        self.assertTrue(any("create" in call for call in runner.calls))

    def test_a_non_empty_adjustments_object_stops_before_reservation(self):
        message = self.assert_stopped(self.run_with_cost(
            {"credits": 1, "credits_exact": 1,
             "adjustments": {"resolution": {"requested": "1080p", "effective": "720p"}}}))
        self.assertIn("declared it would adjust", message)
        self.assertIn("1080p", message, "the coercion must not be lost from the report")
        self.assertIn("720p", message)

    def test_a_non_empty_adjustments_array_stops_before_reservation(self):
        message = self.assert_stopped(self.run_with_cost(
            {"credits": 1, "adjustments": [{"duration": {"requested": 15, "effective": 10}}]}))
        self.assertIn("declared it would adjust", message)
        self.assertIn("duration", message)

    def test_an_unrecognised_scalar_adjustment_stops_before_reservation(self):
        message = self.assert_stopped(self.run_with_cost(
            {"credits": 1, "adjustments": "resolution coerced"}))
        self.assertIn("unrecognised adjustments", message)

    def test_absent_null_and_empty_adjustments_are_valid_cost_paths(self):
        for payload, state in (({"credits": 1}, "absent"),
                               ({"credits": 1, "adjustments": None}, "null"),
                               ({"credits": 1, "adjustments": {}}, "empty"),
                               ({"credits": 1, "adjustments": []}, "empty")):
            with self.subTest(payload=payload):
                result, runner, observed = self.run_with_cost(payload)
                self.assertNotIsInstance(result, executor.GateFailure)
                self.assertTrue(any("create" in call for call in runner.calls))
                self.assertTrue(observed["reserve_called"])
                self.assertEqual(result["cost_preflight"]["adjustments_state"], state)

    def test_a_successful_run_reports_the_adjustment_check(self):
        result, _, observed = self.run_with_cost({"credits": 1, "adjustments": {}})
        self.assertTrue(observed["reserve_called"])
        self.assertIn("adjustments_state", result["cost_preflight"])
        self.assertIn("adjustments", result["cost_preflight"])
        self.assertIsNone(result["cost_preflight"]["adjustments"])


class PolicyDocumentationTests(unittest.TestCase):
    def test_the_readback_policy_is_stated_once_and_not_contradicted(self):
        text = (SKILL_ROOT / "references" / "execution-and-retrospective-gates.md").read_text(
            encoding="utf-8")
        self.assertNotIn("If the provider cannot\nshow what it will run, the workflow stops", text)
        self.assertNotIn("provider-effective prompt, media roles or parameters cannot be read back",
                         text)
        self.assertIn("execution may still proceed on that honest unknown", text)
        self.assertIn("declares non-empty `adjustments`", text)
        self.assertIn("only when it was captured", text)

    def test_the_docs_do_not_claim_runtime_readiness(self):
        for name in ("README.md",):
            text = (SKILL_ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("production ready", text.lower())


if __name__ == "__main__":
    unittest.main()
