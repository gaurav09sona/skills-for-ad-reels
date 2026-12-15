from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
from pathlib import Path

if sys.version_info < (3, 10):
    raise unittest.SkipTest("gum sdk tests require Python 3.10+")

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sdk"))

import gum.cli as gum_cli
import gum.deploy as gum_deploy
from gum.client import (
    CreatedProjectApiKey,
    DeployRef,
    GumAPIError,
    LeaseStatus,
    LogLine,
    ProjectApiKey,
    RunRecord,
    RunRef,
    RunnerStatus,
)
from gum.deploy import DeployResult, DiscoveredJob


class _FakeRunsAPI:
    def __init__(self) -> None:
        self.cancelled: list[str] = []
        self.cancelled_jobs: list[str] = []
        self.replayed: list[str] = []
        self.logs_requested: list[str] = []
        self.get_requested: list[str] = []
        self.list_admin_args: list[bool] = []
        self._run = RunRecord(
            id="run_123",
            job_id="job_export",
            status="running",
            attempt=1,
            trigger_type="enqueue",
            failure_reason=None,
            replay_of=None,
        )
        self._logs = [
            LogLine(attempt_id="att_1", stream="stdout", message="starting export"),
            LogLine(attempt_id="att_1", stream="stdout", message="building csv"),
        ]

    def get(self, run_id: str) -> RunRecord:
        self.get_requested.append(run_id)
        return self._run

    def replay(self, run_id: str) -> RunRef:
        self.replayed.append(run_id)
        return RunRef(id="run_999", status="queued")

    def cancel(self, run_id: str) -> RunRef:
        self.cancelled.append(run_id)
        return RunRef(id=run_id, status="canceled")

    def cancel_job(self, run_id: str):
        self.cancelled_jobs.append(run_id)
        return type("JobRef", (), {"run_id": run_id, "job_id": "job_export", "enabled": False})()

    def logs(self, run_id: str) -> list[LogLine]:
        self.logs_requested.append(run_id)
        return list(self._logs)

    def list(self, *, admin: bool = False) -> list[RunRecord]:
        self.list_admin_args.append(admin)
        return [self._run]


class _FakeClient:
    def __init__(self) -> None:
        self.runs = _FakeRunsAPI()
        self.admin = _FakeAdminAPI()
        self.secrets = _FakeSecretsAPI()
        self.projects = _FakeProjectsAPI()
        self.project_api_keys = _FakeProjectApiKeysAPI()


class _FakeAdminAPI:
    def runners(self) -> list[RunnerStatus]:
        return [
            RunnerStatus(
                id="runner_1",
                compute_class="high-mem",
                cpu_cores=4,
                memory_mb=4096,
                active_cpu_cores=2,
                active_memory_mb=2048,
                max_concurrent_leases=2,
                last_heartbeat_at_epoch_ms=123456,
                active_lease_count=1,
            )
        ]

    def leases(self) -> list[LeaseStatus]:
        return [
            LeaseStatus(
                lease_id="lease_1",
                run_id="run_123",
                attempt_id="att_1",
                runner_id="runner_1",
                expires_at_epoch_ms=999999,
                cancel_requested=False,
            )
        ]


class _FakeSecretsAPI:
    def __init__(self) -> None:
        self._values = {
            ("prod", "RESEND_API_KEY"): "re_test",
        }
        self.set_calls: list[tuple[str, str, str | None]] = []
        self.delete_calls: list[tuple[str, str | None]] = []

    def set(self, name: str, value: str, *, environment: str | None = None):
        env = environment or "prod"
        self._values[(env, name)] = value
        self.set_calls.append((name, value, environment))
        return type(
            "SecretMetadata",
            (),
            {
                "name": name,
                "environment": env,
                "backend": "memory",
                "updated_at_epoch_ms": 123,
                "last_used_at_epoch_ms": None,
            },
        )()

    def list(self, *, environment: str | None = None):
        env = environment or "prod"
        out = []
        for (secret_env, secret_name), _ in sorted(self._values.items()):
            if secret_env != env:
                continue
            out.append(
                type(
                    "SecretMetadata",
                    (),
                    {
                        "name": secret_name,
                        "environment": secret_env,
                        "backend": "memory",
                        "updated_at_epoch_ms": 123,
                        "last_used_at_epoch_ms": None,
                    },
                )()
            )
        return out

    def delete(self, name: str, *, environment: str | None = None) -> bool:
        env = environment or "prod"
        self.delete_calls.append((name, environment))
        return self._values.pop((env, name), None) is not None


class _FakeAuthAPI:
    def __init__(self) -> None:
        self.started = False
        self.polled: list[str] = []

    def start_device(self):
        self.started = True
        return type(
            "DeviceStart",
            (),
            {
                "device_code": "dev_code_123",
                "user_code": "ABCD-EFGH",
                "verification_uri": "https://usegum.io/device",
                "expires_in_secs": 60,
                "interval_secs": 1,
            },
        )()

    def poll_device(self, device_code: str):
        self.polled.append(device_code)
        return type(
            "DevicePoll",
            (),
            {
                "status": "approved",
                "access_token": "gum_usr_token",
                "refresh_token": "gum_ref_token",
                "user_id": "usr_123",
                "github_login": "ekomotu",
                "current_project_id": "proj_live",
                "interval_secs": None,
            },
        )()


class _FakeProjectsAPI:
    def list(self):
        return [type("ProjectMembership", (), {"project_id": "proj_live", "role": "developer"})()]


class _FakeProjectApiKeysAPI:
    def __init__(self) -> None:
        self.create_calls: list[str] = []
        self.revoke_calls: list[str] = []
        self._api_keys = [
            ProjectApiKey(
                id="pak_123",
                project_id="proj_live",
                name="default",
                created_at_epoch_ms=123,
                last_used_at_epoch_ms=None,
                created_by_user_id="usr_123",
                revoked_at_epoch_ms=None,
            )
        ]

    def create(self, name: str) -> CreatedProjectApiKey:
        self.create_calls.append(name)
        return CreatedProjectApiKey(
            api_key="gum_live_new_key",
            metadata=ProjectApiKey(
                id="pak_new",
                project_id="proj_live",
                name=name,
                created_at_epoch_ms=456,
                last_used_at_epoch_ms=None,
                created_by_user_id="usr_123",
                revoked_at_epoch_ms=None,
            ),
        )

    def list(self) -> list[ProjectApiKey]:
        return list(self._api_keys)

    def revoke(self, key_id: str) -> bool:
        self.revoke_calls.append(key_id)
        return True

class CliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = _FakeClient()
        self._old_default_client = gum_cli.default_client
        self._old_store_admin_key = gum_cli.store_admin_key
        self._old_clear_admin_key = gum_cli.clear_admin_key
        self._old_store_api_credentials = gum_cli.store_api_credentials
        self._old_store_user_session = gum_cli.store_user_session
        self._old_set_current_project_id = gum_cli.set_current_project_id
        self._old_clear_api_credentials = gum_cli.clear_api_credentials
        self._old_default_api_base_url = gum_cli.default_api_base_url
        self._old_load_admin_key = gum_cli.load_admin_key
        self._old_default_admin_key = gum_cli.default_admin_key
        self._old_getpass = gum_cli.getpass.getpass
        self._old_sleep = gum_cli.time.sleep
        self._old_gum_client = gum_cli.GumClient
        self._old_deploy_project = gum_deploy.deploy_project
        gum_cli.default_client = lambda: self.client
        gum_cli.default_admin_key = lambda: None

    def tearDown(self) -> None:
        gum_cli.default_client = self._old_default_client
        gum_cli.store_admin_key = self._old_store_admin_key
        gum_cli.clear_admin_key = self._old_clear_admin_key
        gum_cli.store_api_credentials = self._old_store_api_credentials
        gum_cli.store_user_session = self._old_store_user_session
        gum_cli.set_current_project_id = self._old_set_current_project_id
        gum_cli.clear_api_credentials = self._old_clear_api_credentials
        gum_cli.default_api_base_url = self._old_default_api_base_url
        gum_cli.load_admin_key = self._old_load_admin_key
        gum_cli.default_admin_key = self._old_default_admin_key
        gum_cli.getpass.getpass = self._old_getpass
        gum_cli.time.sleep = self._old_sleep
        gum_cli.GumClient = self._old_gum_client
        gum_deploy.deploy_project = self._old_deploy_project

    def test_get_command_prints_run_details(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["get", "run_123"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("Run:      run_123", output)
        self.assertIn("Job:      export", output)
        self.assertIn("Status:   running", output)

    def test_list_command_prints_recent_runs(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["list"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(self.client.runs.list_admin_args, [False])
        output = stdout.getvalue()
        self.assertIn("RUN ID", output)
        self.assertIn("run_123", output)
        self.assertIn("export", output)

    def test_logs_command_prints_log_lines(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["logs", "run_123"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("[stdout] starting export", output)
        self.assertIn("[stdout] building csv", output)

    def test_cancel_run_command_calls_api(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["cancel", "run", "run_123"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(self.client.runs.cancelled, ["run_123"])
        self.assertIn("Canceled run run_123 (canceled)", stdout.getvalue())

    def test_cancel_job_command_calls_api(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["cancel", "job", "run_123"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(self.client.runs.cancelled_jobs, ["run_123"])
        self.assertIn("Canceled job job_export via run run_123", stdout.getvalue())

    def test_legacy_cancel_command_maps_to_run_cancel(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["cancel", "run_123"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(self.client.runs.cancelled, ["run_123"])
        self.assertIn("Canceled run run_123 (canceled)", stdout.getvalue())

    def test_secrets_set_uses_hidden_prompt_when_value_missing(self) -> None:
        gum_cli.getpass.getpass = lambda _prompt: "re_new_secret"
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["secrets", "set", "RESEND_API_KEY"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            self.client.secrets.set_calls,
            [("RESEND_API_KEY", "re_new_secret", None)],
        )
        self.assertIn("Secret saved", stdout.getvalue())

    def test_secrets_list_prints_metadata_table(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["secrets", "list"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("NAME", output)
        self.assertIn("RESEND_API_KEY", output)

    def test_secrets_delete_prints_confirmation(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["secrets", "delete", "RESEND_API_KEY"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(self.client.secrets.delete_calls, [("RESEND_API_KEY", None)])
        self.assertIn("Deleted secret RESEND_API_KEY (env=prod)", stdout.getvalue())

    def test_projects_list_prints_memberships(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["projects", "list"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("PROJECT ID", output)
        self.assertIn("proj_live", output)

    def test_projects_use_stores_current_project(self) -> None:
        selected: list[str | None] = []
        gum_cli.set_current_project_id = lambda project_id: selected.append(project_id)
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["projects", "use", "proj_live"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(selected, ["proj_live"])
        self.assertIn("Current project: proj_live", stdout.getvalue())

    def test_api_keys_create_prints_raw_key_once(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["api-keys", "create", "--name", "ci"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(self.client.project_api_keys.create_calls, ["ci"])
        output = stdout.getvalue()
        self.assertIn("Project API key created", output)
        self.assertIn("gum_live_new_key", output)

    def test_api_keys_list_prints_metadata_table(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["api-keys", "list"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("ID", output)
        self.assertIn("pak_123", output)
        self.assertIn("default", output)

    def test_api_keys_revoke_prints_confirmation(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["api-keys", "revoke", "pak_123"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(self.client.project_api_keys.revoke_calls, ["pak_123"])
        self.assertIn("Revoked project API key pak_123", stdout.getvalue())

    def test_live_once_renders_live_frame(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["live", "run_123", "--once", "--lines", "1"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("GUM LIVE", output)
        self.assertIn("run:      run_123", output)
        self.assertIn("[stdout] building csv", output)

    def test_live_without_run_id_renders_admin_dashboard(self) -> None:
        gum_cli.load_admin_key = lambda _: "admin-secret"
        gum_cli.getpass.getpass = lambda _: "passphrase"
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["live", "--once"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("GUM ADMIN", output)
        self.assertIn("runner_1", output)
        self.assertIn("lease_1", output)

    def test_api_errors_go_to_stderr(self) -> None:
        def boom(_: str) -> RunRecord:
            raise GumAPIError("GET /v1/runs/run_123 failed")

        self.client.runs.get = boom  # type: ignore[method-assign]
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = gum_cli.main(["get", "run_123"])
        self.assertEqual(exit_code, 1)
        self.assertIn("GET /v1/runs/run_123 failed", stderr.getvalue())

    def test_admin_login_stores_encrypted_credentials(self) -> None:
        stored: list[tuple[str, str]] = []
        gum_cli.store_admin_key = lambda admin_key, passphrase: stored.append((admin_key, passphrase))
        prompts = iter(["real-admin-key", "1234", "1234"])
        gum_cli.getpass.getpass = lambda _: next(prompts)
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["admin", "login"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(stored, [("real-admin-key", "1234")])
        self.assertIn("Stored admin credentials for Gum.", stdout.getvalue())

    def test_admin_logout_clears_stored_credentials(self) -> None:
        gum_cli.clear_admin_key = lambda: True
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["admin", "logout"])
        self.assertEqual(exit_code, 0)
        self.assertIn("Cleared stored admin credentials.", stdout.getvalue())

    def test_login_stores_user_credentials(self) -> None:
        stored: list[tuple[str, str | None]] = []
        gum_cli.store_api_credentials = lambda api_key, api_base_url=None: stored.append((api_key, api_base_url))
        gum_cli.default_api_base_url = lambda _default: "https://api.gum.cloud"
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["login", "--api-key", "gum_live_test"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(stored, [("gum_live_test", "https://api.gum.cloud")])
        self.assertIn("Stored Gum API credentials.", stdout.getvalue())
        self.assertIn("API: https://api.gum.cloud", stdout.getvalue())

    def test_login_device_flow_stores_user_session(self) -> None:
        stored_sessions: list[dict[str, str | None]] = []
        selected_projects: list[str | None] = []
        gum_cli.store_user_session = lambda access_token, **kwargs: stored_sessions.append(
            {"access_token": access_token, **kwargs}
        )
        gum_cli.set_current_project_id = lambda project_id: selected_projects.append(project_id)
        gum_cli.default_api_base_url = lambda _default: "https://api.gum.cloud"
        gum_cli.time.sleep = lambda _secs: None

        class _LoginClient:
            def __init__(self, **_kwargs) -> None:
                self.auth = _FakeAuthAPI()
                self.projects = _FakeProjectsAPI()

        gum_cli.GumClient = _LoginClient

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["login"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(selected_projects, ["proj_live"])
        self.assertEqual(len(stored_sessions), 1)
        self.assertEqual(stored_sessions[0]["access_token"], "gum_usr_token")
        self.assertEqual(stored_sessions[0]["refresh_token"], "gum_ref_token")
        self.assertEqual(stored_sessions[0]["user_id"], "usr_123")
        self.assertEqual(stored_sessions[0]["github_login"], "ekomotu")
        self.assertEqual(stored_sessions[0]["current_project_id"], "proj_live")
        self.assertIn("Stored Gum user session.", stdout.getvalue())
        self.assertIn("Project: proj_live", stdout.getvalue())

    def test_logout_clears_user_credentials(self) -> None:
        gum_cli.clear_api_credentials = lambda: True
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["logout"])
        self.assertEqual(exit_code, 0)
        self.assertIn("Cleared stored Gum API credentials.", stdout.getvalue())

    def test_admin_dashboard_unlocks_before_requesting_admin_data(self) -> None:
        gum_cli.load_admin_key = lambda passphrase: "admin-secret" if passphrase == "1234" else ""
        gum_cli.getpass.getpass = lambda _: "1234"
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["admin", "--once"])
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("GUM ADMIN", output)
        self.assertIn("runner_1", output)

    def test_admin_runs_list_uses_unlocked_admin_key(self) -> None:
        gum_cli.load_admin_key = lambda _: "admin-secret"
        gum_cli.getpass.getpass = lambda _: "1234"
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["admin", "runs", "list"])
        self.assertEqual(exit_code, 0)
        self.assertIn("run_123", stdout.getvalue())

    def test_admin_runs_list_uses_env_admin_key_without_unlock_prompt(self) -> None:
        gum_cli.default_admin_key = lambda: "env-admin-secret"
        gum_cli.load_admin_key = lambda _: (_ for _ in ()).throw(
            AssertionError("load_admin_key should not be called when env key exists")
        )
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(["admin", "runs", "list"])
        self.assertEqual(exit_code, 0)
        self.assertIn("run_123", stdout.getvalue())

    def test_admin_runs_list_fails_with_missing_stored_credentials(self) -> None:
        gum_cli.load_admin_key = lambda _: (_ for _ in ()).throw(
            gum_cli.AdminAuthError("no stored admin credentials; run `gum admin login` first")
        )
        gum_cli.getpass.getpass = lambda _: "1234"
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = gum_cli.main(["admin", "runs", "list"])
        self.assertEqual(exit_code, 1)
        self.assertIn("no stored admin credentials", stderr.getvalue())
        self.assertNotIn("admin-secret", stderr.getvalue())

    def test_admin_runs_list_fails_with_invalid_passphrase(self) -> None:
        gum_cli.load_admin_key = lambda _: (_ for _ in ()).throw(
            gum_cli.AdminAuthError("invalid passphrase")
        )
        gum_cli.getpass.getpass = lambda _: "wrong-passphrase"
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = gum_cli.main(["admin", "runs", "list"])
        self.assertEqual(exit_code, 1)
        self.assertIn("invalid passphrase", stderr.getvalue())
        self.assertNotIn("wrong-passphrase", stderr.getvalue())

    def test_filter_runs_matches_job_id_and_status(self) -> None:
        filtered = gum_cli.filter_runs([self.client.runs._run], "export")
        self.assertEqual(len(filtered), 1)
        filtered = gum_cli.filter_runs([self.client.runs._run], "running")
        self.assertEqual(len(filtered), 1)
        filtered = gum_cli.filter_runs([self.client.runs._run], "missing")
        self.assertEqual(filtered, [])

    def test_render_view_tabs_marks_active_view(self) -> None:
        tabs = gum_cli.render_view_tabs("runners")
        self.assertIn("[2:runners]", tabs)
        self.assertIn("1:runs", tabs)
        self.assertIn("3:leases", tabs)

    def test_render_runs_panel_uses_status_symbol_for_selected_run(self) -> None:
        lines = gum_cli.render_runs_panel([self.client.runs._run], 0)
        self.assertIn("> ●", lines[1])

    def test_init_command_writes_project_files(self) -> None:
        old_cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp_dir:
            os.chdir(tmp_dir)
            stdout = io.StringIO()
            try:
                with redirect_stdout(stdout):
                    exit_code = gum_cli.main(
                        [
                            "init",
                            "--project-id",
                            "proj_live",
                            "--api-base-url",
                            "https://api.gum.example",
                        ]
                    )
            finally:
                os.chdir(old_cwd)

            root = Path(tmp_dir)
            self.assertEqual(exit_code, 0)
            self.assertTrue((root / "gum.toml").exists())
            self.assertTrue((root / ".env.example").exists())
            self.assertIn("Gum init", stdout.getvalue())
            self.assertIn("gum deploy", stdout.getvalue())

    def test_deploy_command_prints_cloud_summary(self) -> None:
        calls: list[tuple[str | None, str | None]] = []

        def fake_deploy_project(*, project_id: str | None = None, api_base_url: str | None = None) -> DeployResult:
            calls.append((project_id, api_base_url))
            return DeployResult(
                project_root=Path("/tmp/demo"),
                project_id=project_id or "proj_live",
                api_base_url=api_base_url or "https://api.gum.example",
                bundle_path=Path("/tmp/bundle.tar.gz"),
                jobs=[
                    DiscoveredJob(
                        id="job_sync_customer",
                        name="sync_customer",
                        handler_ref="jobs:sync_customer",
                        trigger_mode="manual",
                        schedule_expr=None,
                        retries=3,
                        timeout_secs=300,
                        rate_limit_spec="openai_limit:60/m",
                        concurrency_limit=5,
                        cpu_cores=2,
                        memory_mb=1024,
                        key_field="customer_id",
                        compute_class=None,
                        required_secret_names=[],
                        module_path="jobs.py",
                    )
                ],
                deploy=DeployRef(id="dep_test", registered_jobs=1),
                added_dependencies=["resend"],
                bootstrapped_project_config=True,
            )

        gum_deploy.deploy_project = fake_deploy_project
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = gum_cli.main(
                [
                    "deploy",
                    "--project-id",
                    "proj_live",
                    "--api-base-url",
                    "https://api.gum.example",
                ]
            )

        self.assertEqual(exit_code, 0)
        self.assertEqual(calls, [("proj_live", "https://api.gum.example")])
        output = stdout.getvalue()
        self.assertIn("Gum deploy", output)
        self.assertIn("Project: proj_live", output)
        self.assertIn("Created: gum.toml", output)
        self.assertIn("Added dependencies: resend", output)
        self.assertIn("Active jobs", output)
        self.assertIn("  - sync_customer", output)
        self.assertIn("mode:      manual", output)
        self.assertIn("cpu:       2", output)
        self.assertIn("memory:    1024mb", output)
        self.assertIn("Deploy", output)
        self.assertIn("id:       dep_test", output)

    def test_render_deploy_summary_shows_next_interval_run(self) -> None:
        result = DeployResult(
            project_root=Path("/tmp/demo"),
            project_id="proj_live",
            api_base_url="https://api.gum.example",
            bundle_path=Path("/tmp/bundle.tar.gz"),
            jobs=[
                DiscoveredJob(
                    id="job_sync_customer",
                    name="sync_customer",
                    handler_ref="jobs:sync_customer",
                    trigger_mode="schedule",
                    schedule_expr="10m",
                    retries=0,
                    timeout_secs=300,
                    rate_limit_spec=None,
                    concurrency_limit=None,
                    cpu_cores=None,
                    memory_mb=None,
                    key_field=None,
                    compute_class=None,
                    required_secret_names=[],
                    module_path="jobs.py",
                )
            ],
            deploy=DeployRef(id="dep_test", registered_jobs=1),
        )

        original_now = gum_cli._now_utc
        gum_cli._now_utc = lambda: datetime(2026, 5, 5, 14, 0, tzinfo=timezone.utc)
        try:
            output = gum_cli.render_deploy_summary(result)
        finally:
            gum_cli._now_utc = original_now

        self.assertIn("next run:  2026-05-05 14:10 UTC", output)

    def test_render_deploy_summary_shows_next_cron_run(self) -> None:
        result = DeployResult(
            project_root=Path("/tmp/demo"),
            project_id="proj_live",
            api_base_url="https://api.gum.example",
            bundle_path=Path("/tmp/bundle.tar.gz"),
            jobs=[
                DiscoveredJob(
                    id="job_weekday_digest",
                    name="weekday_digest",
                    handler_ref="jobs:weekday_digest",
                    trigger_mode="schedule",
                    schedule_expr="cron:tz=America/New_York;0 9 * * 1-5",
                    retries=0,
                    timeout_secs=300,
                    rate_limit_spec=None,
                    concurrency_limit=None,
                    cpu_cores=None,
                    memory_mb=None,
                    key_field=None,
                    compute_class=None,
                    required_secret_names=[],
                    module_path="jobs.py",
                )
            ],
            deploy=DeployRef(id="dep_test", registered_jobs=1),
        )

        original_now = gum_cli._now_utc
        gum_cli._now_utc = lambda: datetime(2026, 5, 5, 12, 0, tzinfo=timezone.utc)
        try:
            output = gum_cli.render_deploy_summary(result)
        finally:
            gum_cli._now_utc = original_now

        self.assertIn("next run:  2026-05-05 13:00 UTC", output)


if __name__ == "__main__":
    unittest.main()
