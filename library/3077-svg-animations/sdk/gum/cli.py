from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import getpass
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from typing import Iterable
from zoneinfo import ZoneInfo

try:
    import curses
except ModuleNotFoundError:  # pragma: no cover - exercised on Windows CI
    curses = None  # type: ignore[assignment]

from .auth import (
    AdminAuthError,
    UserAuthError,
    clear_admin_key,
    clear_api_credentials,
    default_admin_key,
    default_api_base_url,
    load_admin_key,
    set_current_project_id,
    store_admin_key,
    store_api_credentials,
    store_user_session,
)
from .client import (
    DEFAULT_API_BASE_URL,
    DeviceAuthPoll,
    GumAPIError,
    GumClient,
    LeaseStatus,
    LogLine,
    ProjectMembership,
    RunRecord,
    RunnerStatus,
    default_client,
)


TERMINAL_RUN_STATUSES = {"succeeded", "failed", "timed_out", "canceled"}
RUN_FAILURE_STATUSES = {"failed", "timed_out"}
CONSOLE_VIEWS = ("runs", "runners", "leases")
STATUS_SYMBOLS = {
    "queued": "○",
    "running": "●",
    "failed": "×",
    "timed_out": "!",
    "canceled": "■",
    "succeeded": "✓",
}


@dataclass
class AdminConsoleState:
    view: str = "runs"
    selected_index: int = 0
    filter_query: str = ""
    filter_mode: bool = False
    message: str = ""
    message_level: str = "info"


def normalize_argv(argv: list[str]) -> list[str]:
    if len(argv) == 2 and argv[0] == "cancel" and argv[1] not in {"run", "job"}:
        return ["cancel", "run", argv[1]]
    return argv


def main(argv: list[str] | None = None) -> int:
    argv = normalize_argv(argv if argv is not None else sys.argv[1:])
    parser = argparse.ArgumentParser(prog="gum")
    subparsers = parser.add_subparsers(dest="command", required=True)

    login_parser = subparsers.add_parser("login", help="store Gum API credentials locally")
    login_parser.add_argument("--api-key")
    login_parser.add_argument("--api-base-url")

    subparsers.add_parser("logout", help="remove stored Gum API credentials")

    init_parser = subparsers.add_parser("init", help="create Gum project config")
    init_parser.add_argument("--project-id", default="proj_dev")
    init_parser.add_argument("--api-base-url", default=DEFAULT_API_BASE_URL)
    init_parser.add_argument("--force", action="store_true")

    deploy_parser = subparsers.add_parser("deploy", help="package and register the current project")
    deploy_parser.add_argument("--project-id")
    deploy_parser.add_argument("--api-base-url")

    secrets_parser = subparsers.add_parser("secrets", help="manage project secrets")
    secrets_subparsers = secrets_parser.add_subparsers(dest="secrets_command", required=True)
    secrets_set_parser = secrets_subparsers.add_parser("set", help="set one secret value")
    secrets_set_parser.add_argument("name")
    secrets_set_parser.add_argument("--value")
    secrets_set_parser.add_argument("--env")
    secrets_list_parser = secrets_subparsers.add_parser("list", help="list secret names")
    secrets_list_parser.add_argument("--env")
    secrets_delete_parser = secrets_subparsers.add_parser("delete", help="delete one secret")
    secrets_delete_parser.add_argument("name")
    secrets_delete_parser.add_argument("--env")

    projects_parser = subparsers.add_parser("projects", help="inspect and select projects")
    projects_subparsers = projects_parser.add_subparsers(dest="projects_command", required=True)
    projects_subparsers.add_parser("list", help="list accessible projects")
    projects_use_parser = projects_subparsers.add_parser("use", help="set the current project")
    projects_use_parser.add_argument("project_id")

    api_keys_parser = subparsers.add_parser("api-keys", help="manage project API keys")
    api_keys_subparsers = api_keys_parser.add_subparsers(dest="api_keys_command", required=True)
    api_keys_create_parser = api_keys_subparsers.add_parser("create", help="create one project API key")
    api_keys_create_parser.add_argument("--name", default="default")
    api_keys_subparsers.add_parser("list", help="list project API keys")
    api_keys_revoke_parser = api_keys_subparsers.add_parser("revoke", help="revoke one project API key")
    api_keys_revoke_parser.add_argument("key_id")

    list_parser = subparsers.add_parser("list", help="show recent runs")
    list_parser.add_argument("--limit", type=int, default=20)

    get_parser = subparsers.add_parser("get", help="show one run")
    get_parser.add_argument("run_id")

    logs_parser = subparsers.add_parser("logs", help="show logs for one run")
    logs_parser.add_argument("run_id")
    logs_parser.add_argument("--attempt")

    cancel_parser = subparsers.add_parser("cancel", help="cancel one run or disable one job")
    cancel_subparsers = cancel_parser.add_subparsers(dest="cancel_command", required=True)
    cancel_run_parser = cancel_subparsers.add_parser("run", help="cancel one run")
    cancel_run_parser.add_argument("run_id")
    cancel_job_parser = cancel_subparsers.add_parser("job", help="cancel the job for one run")
    cancel_job_parser.add_argument("run_id")

    replay_parser = subparsers.add_parser("replay", help="replay one run")
    replay_parser.add_argument("run_id")

    live_parser = subparsers.add_parser("live", help="live terminal dashboard")
    live_parser.add_argument("run_id", nargs="?")
    live_parser.add_argument("--interval", type=float, default=1.0)
    live_parser.add_argument("--lines", type=int, default=20)
    live_parser.add_argument("--once", action="store_true")

    admin_parser = subparsers.add_parser("admin", help="admin and support commands")
    admin_parser.add_argument("--interval", type=float, default=1.0)
    admin_parser.add_argument("--lines", type=int, default=20)
    admin_parser.add_argument("--once", action="store_true")
    admin_subparsers = admin_parser.add_subparsers(dest="admin_command")

    admin_subparsers.add_parser("login", help="store an encrypted admin key locally")
    admin_subparsers.add_parser("logout", help="remove stored admin credentials")

    admin_runs_parser = admin_subparsers.add_parser("runs", help="inspect runs")
    admin_runs_subparsers = admin_runs_parser.add_subparsers(dest="admin_runs_command", required=True)
    admin_runs_list_parser = admin_runs_subparsers.add_parser("list", help="show recent runs")
    admin_runs_list_parser.add_argument("--limit", type=int, default=20)
    admin_runs_get_parser = admin_runs_subparsers.add_parser("get", help="show one run")
    admin_runs_get_parser.add_argument("run_id")

    admin_logs_parser = admin_subparsers.add_parser("logs", help="show logs for one run")
    admin_logs_parser.add_argument("run_id")
    admin_logs_parser.add_argument("--attempt")

    admin_runners_parser = admin_subparsers.add_parser("runners", help="inspect runners")
    admin_runners_parser.add_subparsers(dest="admin_runners_command", required=True).add_parser(
        "list", help="show runners"
    )

    admin_leases_parser = admin_subparsers.add_parser("leases", help="inspect active leases")
    admin_leases_parser.add_subparsers(dest="admin_leases_command", required=True).add_parser(
        "list", help="show leases"
    )

    args = parser.parse_args(argv)

    if args.command == "login":
        try:
            raw_api_key = args.api_key or os.environ.get("GUM_API_KEY")
            api_base_url = (
                args.api_base_url
                or os.environ.get("GUM_API_BASE_URL")
                or default_api_base_url(DEFAULT_API_BASE_URL)
            )
            if raw_api_key is not None:
                api_key = raw_api_key.strip()
                if not api_key:
                    raise UserAuthError("api key cannot be empty")
                store_api_credentials(api_key, api_base_url=api_base_url)
                print("Stored Gum API credentials.")
                print(f"API: {api_base_url}")
                print("")
                print("Next:")
                print("  1. Add @gum.job(...) functions to your project.")
                print("  2. Run: gum deploy")
                return 0

            client = GumClient(base_url=api_base_url)
            started = client.auth.start_device()
            print("Gum device login")
            print(f"Open: {started.verification_uri}")
            print(f"Code: {started.user_code}")
            print("")
            print("Waiting for approval...")
            approved = wait_for_device_auth_approval(client, started)
            current_project_id = approved.current_project_id
            if current_project_id is None:
                session_client = GumClient(
                    base_url=api_base_url,
                    access_token=approved.access_token,
                )
                projects = session_client.projects.list()
                current_project_id = select_current_project(projects)
            set_current_project_id(current_project_id)
            store_user_session(
                approved.access_token,
                refresh_token=approved.refresh_token,
                user_id=approved.user_id,
                github_login=approved.github_login,
                current_project_id=current_project_id,
                api_base_url=api_base_url,
            )
        except UserAuthError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print("Stored Gum user session.")
        print(f"API: {api_base_url}")
        if current_project_id:
            print(f"Project: {current_project_id}")
        print("")
        print("Next:")
        print("  1. Add @gum.job(...) functions to your project.")
        print("  2. Run: gum deploy")
        return 0

    if args.command == "logout":
        try:
            cleared = clear_api_credentials()
        except UserAuthError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        if cleared:
            print("Cleared stored Gum API credentials.")
        else:
            print("No stored Gum API credentials.")
        return 0

    if args.command == "init":
        from .deploy import DeployError, init_project

        try:
            result = init_project(
                project_id=args.project_id,
                api_base_url=args.api_base_url,
                force=args.force,
            )
        except DeployError as exc:
            print(str(exc), file=sys.stderr)
            return 1

        print(render_init_summary(result))
        return 0

    if args.command == "deploy":
        from .deploy import DeployError, deploy_project

        try:
            result = deploy_project(project_id=args.project_id, api_base_url=args.api_base_url)
        except DeployError as exc:
            print(str(exc), file=sys.stderr)
            return 1

        print(render_deploy_summary(result))
        return 0

    try:
        client = default_client()
        if args.command == "list":
            runs = client.runs.list()[: args.limit]
            print(render_run_table(runs))
            return 0

        if args.command == "get":
            run = client.runs.get(args.run_id)
            print(render_run_record(run))
            return 0

        if args.command == "logs":
            logs = client.runs.logs(args.run_id)
            print(render_logs(logs, attempt_id=args.attempt))
            return 0

        if args.command == "secrets":
            environment = args.env if hasattr(args, "env") else None
            if args.secrets_command == "set":
                value = args.value
                if value is None:
                    value = getpass.getpass(f"{args.name}: ")
                if not str(value).strip():
                    raise UserAuthError("secret value cannot be empty")
                metadata = client.secrets.set(
                    args.name,
                    str(value),
                    environment=environment,
                )
                print(render_secret_set(metadata))
                return 0
            if args.secrets_command == "list":
                secrets = client.secrets.list(environment=environment)
                print(render_secret_table(secrets))
                return 0
            if args.secrets_command == "delete":
                client.secrets.delete(args.name, environment=environment)
                target_env = environment or "prod"
                print(f"Deleted secret {args.name} (env={target_env})")
                return 0

        if args.command == "projects":
            if args.projects_command == "list":
                projects = client.projects.list()
                print(render_projects_table(projects))
                return 0
            if args.projects_command == "use":
                projects = client.projects.list()
                project_ids = {project.project_id for project in projects}
                if args.project_id not in project_ids:
                    raise UserAuthError(f"project not found in memberships: {args.project_id}")
                set_current_project_id(args.project_id)
                print(f"Current project: {args.project_id}")
                return 0

        if args.command == "api-keys":
            if args.api_keys_command == "create":
                created = client.project_api_keys.create(args.name)
                print(render_created_project_api_key(created))
                return 0
            if args.api_keys_command == "list":
                api_keys = client.project_api_keys.list()
                print(render_project_api_keys_table(api_keys))
                return 0
            if args.api_keys_command == "revoke":
                client.project_api_keys.revoke(args.key_id)
                print(f"Revoked project API key {args.key_id}")
                return 0

        if args.command == "cancel":
            if args.cancel_command == "run":
                run = client.runs.cancel(args.run_id)
                print(f"Canceled run {run.id} ({run.status})")
                return 0
            if args.cancel_command == "job":
                job = client.runs.cancel_job(args.run_id)
                print(f"Canceled job {job.job_id} via run {job.run_id}")
                return 0
            return 0

        if args.command == "replay":
            run = client.runs.replay(args.run_id)
            print(f"Replayed {run.id} ({run.status})")
            return 0

        if args.command == "live":
            if args.run_id:
                return run_live_view(
                    client=client,
                    run_id=args.run_id,
                    interval_secs=args.interval,
                    log_lines=args.lines,
                    once=args.once,
                )
            admin_client = require_admin_client(client)
            return admin_live_view(
                client=admin_client,
                interval_secs=args.interval,
                once=args.once,
            )

        if args.command == "admin":
            return handle_admin_command(args, client)
    except (GumAPIError, AdminAuthError, UserAuthError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    parser.print_help()
    return 1


def handle_admin_command(args: argparse.Namespace, client: GumClient) -> int:
    if args.admin_command == "login":
        admin_key = getpass.getpass("Admin key: ").strip()
        passphrase = getpass.getpass("Set local passphrase: ")
        confirm = getpass.getpass("Confirm passphrase: ")
        if passphrase != confirm:
            raise AdminAuthError("passphrases do not match")
        store_admin_key(admin_key, passphrase)
        print("Stored admin credentials for Gum.")
        return 0

    if args.admin_command == "logout":
        if clear_admin_key():
            print("Cleared stored admin credentials.")
        else:
            print("No stored admin credentials.")
        return 0

    admin_client = require_admin_client(client)

    if args.admin_command is None:
        if not args.once and sys.stdin.isatty() and sys.stdout.isatty():
            return launch_ratatui_admin(client=admin_client)
        return admin_live_view(
            client=admin_client,
            interval_secs=args.interval,
            once=args.once,
        )

    if args.admin_command == "runs":
        if args.admin_runs_command == "list":
            runs = admin_client.runs.list(admin=True)[: args.limit]
            print(render_run_table(runs))
            return 0
        if args.admin_runs_command == "get":
            run = admin_client.runs.get(args.run_id)
            print(render_run_record(run))
            return 0

    if args.admin_command == "logs":
        logs = admin_client.runs.logs(args.run_id)
        print(render_logs(logs, attempt_id=args.attempt))
        return 0

    if args.admin_command == "runners":
        print(render_runner_table(admin_client.admin.runners()))
        return 0

    if args.admin_command == "leases":
        print(render_lease_table(admin_client.admin.leases()))
        return 0

    raise AdminAuthError("unsupported admin command")


def wait_for_device_auth_approval(client: GumClient, started) -> DeviceAuthPoll:
    deadline = time.time() + started.expires_in_secs
    interval = max(1, started.interval_secs)
    while time.time() < deadline:
        poll = client.auth.poll_device(started.device_code)
        if poll.status == "approved":
            if not poll.access_token or not poll.refresh_token or not poll.user_id or not poll.github_login:
                raise UserAuthError("device login response is incomplete")
            return poll
        if poll.status == "expired":
            raise UserAuthError("device login expired before approval")
        interval = max(1, poll.interval_secs or interval)
        time.sleep(interval)
    raise UserAuthError("device login expired before approval")


def select_current_project(projects: list[ProjectMembership]) -> str | None:
    if not projects:
        return None
    if len(projects) == 1:
        return projects[0].project_id
    if not sys.stdin.isatty():
        raise UserAuthError("multiple projects found; rerun in a terminal to choose one")
    print("Projects:")
    for index, project in enumerate(projects, start=1):
        print(f"  {index}. {project.project_id} ({project.role})")
    while True:
        choice = input("Select project: ").strip()
        if not choice:
            raise UserAuthError("project selection is required")
        if choice.isdigit():
            position = int(choice)
            if 1 <= position <= len(projects):
                return projects[position - 1].project_id
        for project in projects:
            if project.project_id == choice:
                return project.project_id
        print("Invalid project selection.", file=sys.stderr)


def require_admin_client(client: GumClient) -> GumClient:
    admin_key = getattr(client, "admin_key", None) or default_admin_key()
    if admin_key is None:
        passphrase = getpass.getpass("Unlock passphrase: ")
        admin_key = load_admin_key(passphrase)
    if not isinstance(client, GumClient):
        return client
    return GumClient(
        base_url=client.base_url,
        api_key=client.api_key,
        admin_key=admin_key,
        timeout_secs=client.timeout_secs,
    )


def render_init_summary(result) -> str:
    lines = [
        "Gum init",
        f"Root: {result.project_root}",
        "",
    ]
    if result.created:
        lines.append("Created:")
        for path in result.created:
            lines.append(f"  - {path.name}")
    if result.kept:
        if result.created:
            lines.append("")
        lines.append("Kept existing:")
        for path in result.kept:
            lines.append(f"  - {path.name}")
    lines.extend(
        [
            "",
            "Next:",
            "  1. Run: gum login",
            "  2. Add @gum.job(...) functions to your project.",
            "  3. Run: gum deploy",
        ]
    )
    return "\n".join(lines)


def render_deploy_summary(result) -> str:
    now_utc = _now_utc()
    lines = [
        "Gum deploy",
        f"Project: {result.project_id}",
        f"API:     {result.api_base_url}",
        f"Root:    {result.project_root.name}",
        "",
    ]
    if getattr(result, "bootstrapped_project_config", False):
        lines.append("Created: gum.toml")
    added_dependencies = list(getattr(result, "added_dependencies", []) or [])
    if added_dependencies:
        lines.append(f"Added dependencies: {', '.join(added_dependencies)}")
    if getattr(result, "bootstrapped_project_config", False) or added_dependencies:
        lines.append("")
    lines.append("Active jobs")
    if not result.jobs:
        lines.append("  none")
    for job in result.jobs:
        lines.append(f"  - {job.name}")
        for label, value in iter_job_receipt_lines(job, now_utc=now_utc):
            lines.append(f"    {label:<10} {value}")
    lines.extend(
        [
            "",
            "Deploy",
            f"  id:       {result.deploy.id}",
            "  status:   active",
            f"  package:  {result.bundle_path.name}",
            "",
            "Next:",
            "  1. Inspect runs with: gum list",
            "  2. Inspect a run with: gum get <run_id>",
            "  3. Stream logs with: gum logs <run_id>",
        ]
    )
    return "\n".join(lines)


def render_secret_set(metadata) -> str:
    return (
        "Secret saved\n"
        f"Name: {metadata.name}\n"
        f"Env:  {metadata.environment}\n"
        f"Store:{metadata.backend}\n"
        f"At:   {metadata.updated_at_epoch_ms}"
    )


def render_secret_table(secrets: list) -> str:
    if not secrets:
        return "No secrets found."
    lines = ["NAME                     ENV        BACKEND      UPDATED(ms)       LAST_USED(ms)"]
    for secret in secrets:
        last_used = secret.last_used_at_epoch_ms if secret.last_used_at_epoch_ms is not None else "--"
        lines.append(
            f"{secret.name:<24} {secret.environment:<10} {secret.backend:<12} {secret.updated_at_epoch_ms:<16} {last_used}"
        )
    return "\n".join(lines)


def render_projects_table(projects: list[ProjectMembership]) -> str:
    if not projects:
        return "No projects found."
    lines = ["PROJECT ID               ROLE"]
    for project in projects:
        lines.append(f"{project.project_id:<24} {project.role}")
    return "\n".join(lines)


def render_created_project_api_key(created) -> str:
    metadata = created.metadata
    lines = [
        "Project API key created",
        f"ID:       {metadata.id}",
        f"Project:  {metadata.project_id}",
        f"Name:     {metadata.name}",
        f"Created:  {metadata.created_at_epoch_ms}",
        "",
        "API key",
        f"  {created.api_key}",
        "",
        "Store it now. Gum only returns the raw key once.",
    ]
    return "\n".join(lines)


def render_project_api_keys_table(api_keys: list) -> str:
    if not api_keys:
        return "No project API keys found."
    lines = ["ID                       NAME        STATUS    LAST_USED(ms)       CREATED(ms)"]
    for api_key in api_keys:
        status = "revoked" if getattr(api_key, "revoked_at_epoch_ms", None) is not None else "active"
        last_used = (
            str(api_key.last_used_at_epoch_ms)
            if getattr(api_key, "last_used_at_epoch_ms", None) is not None
            else "--"
        )
        lines.append(
            f"{api_key.id:<24} {api_key.name:<11} {status:<9} {last_used:<18} {api_key.created_at_epoch_ms}"
        )
    return "\n".join(lines)


def format_job_policy(job) -> str:
    parts = [job.trigger_mode]
    if job.schedule_expr:
        if str(job.schedule_expr).startswith("cron:"):
            cron_spec = str(job.schedule_expr)[5:]
            timezone = None
            cron_expr = cron_spec
            if cron_spec.startswith("tz="):
                tz_spec, sep, expr = cron_spec.partition(";")
                if sep and expr:
                    timezone = tz_spec[3:]
                    cron_expr = expr
            parts.append(f"cron={cron_expr}")
            if timezone:
                parts.append(f"timezone={timezone}")
        else:
            parts.append(f"every={job.schedule_expr}")
    parts.append(f"retries={job.retries}")
    parts.append(f"timeout={job.timeout_secs}s")
    if getattr(job, "cpu_cores", None):
        parts.append(f"cpu={job.cpu_cores}")
    if job.memory_mb:
        parts.append(f"memory={job.memory_mb}mb")
    if job.rate_limit_spec:
        parts.append(f"rate_limit={job.rate_limit_spec}")
    if job.concurrency_limit:
        parts.append(f"concurrency={job.concurrency_limit}")
    if job.key_field:
        parts.append(f"key={job.key_field}")
    return ", ".join(parts)


def iter_job_receipt_lines(job, *, now_utc: datetime | None = None) -> list[tuple[str, str]]:
    lines: list[tuple[str, str]] = [("mode:", job.trigger_mode)]
    if job.schedule_expr:
        if str(job.schedule_expr).startswith("cron:"):
            cron_spec = str(job.schedule_expr)[5:]
            timezone = None
            cron_expr = cron_spec
            if cron_spec.startswith("tz="):
                tz_spec, sep, expr = cron_spec.partition(";")
                if sep and expr:
                    timezone = tz_spec[3:]
                    cron_expr = expr
            lines.append(("cron:", cron_expr))
            if timezone:
                lines.append(("timezone:", timezone))
        else:
            lines.append(("every:", str(job.schedule_expr)))
        next_run = format_next_scheduled_run(job, now_utc=now_utc)
        if next_run is not None:
            lines.append(("next run:", next_run))
    lines.append(("retries:", str(job.retries)))
    lines.append(("timeout:", f"{job.timeout_secs}s"))
    if getattr(job, "cpu_cores", None):
        lines.append(("cpu:", str(job.cpu_cores)))
    if job.memory_mb:
        lines.append(("memory:", f"{job.memory_mb}mb"))
    if job.rate_limit_spec:
        lines.append(("rate limit:", str(job.rate_limit_spec)))
    if job.concurrency_limit:
        lines.append(("concurrency:", str(job.concurrency_limit)))
    if job.key_field:
        lines.append(("key:", str(job.key_field)))
    return lines


def format_next_scheduled_run(job, *, now_utc: datetime | None = None) -> str | None:
    schedule_expr = getattr(job, "schedule_expr", None)
    if not schedule_expr:
        return None
    next_run = next_scheduled_run_utc(str(schedule_expr), now_utc=now_utc)
    if next_run is None:
        return None
    return next_run.strftime("%Y-%m-%d %H:%M UTC")


def next_scheduled_run_utc(
    schedule_expr: str, *, now_utc: datetime | None = None
) -> datetime | None:
    now = now_utc or _now_utc()
    if schedule_expr.startswith("cron:"):
        return _next_cron_run_utc(schedule_expr[5:], now)
    interval_ms = _parse_interval_ms(schedule_expr)
    if interval_ms is None:
        return None
    return now + timedelta(milliseconds=interval_ms)


def _next_cron_run_utc(cron_spec: str, now_utc: datetime) -> datetime | None:
    timezone_name = "UTC"
    expression = cron_spec.strip()
    if expression.startswith("tz="):
        tz_spec, sep, remainder = expression.partition(";")
        if not sep or not remainder.strip():
            return None
        timezone_name = tz_spec[3:]
        expression = remainder.strip()
    fields = expression.split()
    if len(fields) != 5:
        return None
    try:
        tz = ZoneInfo(timezone_name)
        minute = _parse_cron_field(fields[0], 0, 59, allow_sunday_seven=False)
        hour = _parse_cron_field(fields[1], 0, 23, allow_sunday_seven=False)
        day_of_month = _parse_cron_field(fields[2], 1, 31, allow_sunday_seven=False)
        month = _parse_cron_field(fields[3], 1, 12, allow_sunday_seven=False)
        day_of_week = _parse_cron_field(fields[4], 0, 6, allow_sunday_seven=True)
    except Exception:
        return None

    candidate = now_utc.replace(second=0, microsecond=0) + timedelta(minutes=1)
    for _ in range(5 * 366 * 24 * 60):
        local = candidate.astimezone(tz)
        if (
            minute.contains(local.minute)
            and hour.contains(local.hour)
            and month.contains(local.month)
            and _cron_day_matches(day_of_month, day_of_week, local)
        ):
            return candidate
        candidate += timedelta(minutes=1)
    return None


def _cron_day_matches(day_of_month, day_of_week, local: datetime) -> bool:
    dom_match = day_of_month.contains(local.day)
    weekday = (local.weekday() + 1) % 7
    dow_match = day_of_week.contains(weekday)
    if day_of_month.wildcard and day_of_week.wildcard:
        return True
    if day_of_month.wildcard:
        return dow_match
    if day_of_week.wildcard:
        return dom_match
    return dom_match or dow_match


class _CronField:
    def __init__(self, allowed: set[int], wildcard: bool) -> None:
        self.allowed = allowed
        self.wildcard = wildcard

    def contains(self, value: int) -> bool:
        return value in self.allowed


def _parse_cron_field(expression: str, minimum: int, maximum: int, *, allow_sunday_seven: bool) -> _CronField:
    field = expression.strip()
    if not field:
        raise ValueError("empty cron field")
    wildcard = field == "*"
    allowed: set[int] = set()
    for segment in field.split(","):
        base, step = _parse_cron_step(segment.strip())
        start, end = _parse_cron_base_range(
            base,
            minimum,
            maximum,
            allow_sunday_seven=allow_sunday_seven,
        )
        value = start
        while value <= end:
            allowed.add(value)
            value += step
    return _CronField(allowed=allowed, wildcard=wildcard)


def _parse_cron_step(segment: str) -> tuple[str, int]:
    if "/" not in segment:
        return segment, 1
    base, step_raw = segment.split("/", 1)
    step = int(step_raw)
    if step <= 0:
        raise ValueError("cron step must be positive")
    return base, step


def _parse_cron_base_range(
    base: str,
    minimum: int,
    maximum: int,
    *,
    allow_sunday_seven: bool,
) -> tuple[int, int]:
    if base == "*":
        return minimum, maximum
    if "-" in base:
        start_raw, end_raw = base.split("-", 1)
        start = _parse_cron_number(start_raw, minimum, maximum, allow_sunday_seven=allow_sunday_seven)
        end = _parse_cron_number(end_raw, minimum, maximum, allow_sunday_seven=allow_sunday_seven)
        if end < start:
            raise ValueError("invalid cron range")
        return start, end
    value = _parse_cron_number(base, minimum, maximum, allow_sunday_seven=allow_sunday_seven)
    return value, value


def _parse_cron_number(raw: str, minimum: int, maximum: int, *, allow_sunday_seven: bool) -> int:
    value = int(raw)
    if allow_sunday_seven and value == 7:
        value = 0
    if value < minimum or value > maximum:
        raise ValueError("cron field out of range")
    return value


def _parse_interval_ms(schedule_expr: str) -> int | None:
    trimmed = schedule_expr.strip()
    if len(trimmed) < 2:
        return None
    unit = trimmed[-1]
    try:
        amount = int(trimmed[:-1])
    except ValueError:
        return None
    if amount <= 0:
        return None
    multiplier = {
        "s": 1_000,
        "m": 60_000,
        "h": 3_600_000,
        "d": 86_400_000,
    }.get(unit)
    if multiplier is None:
        return None
    return amount * multiplier


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def launch_ratatui_admin(*, client: GumClient) -> int:
    command, workdir = resolve_admin_tui_command()
    env = {
        **os.environ,
        "GUM_API_BASE_URL": client.base_url,
    }
    if client.admin_key is not None:
        env["GUM_ADMIN_KEY"] = client.admin_key
    try:
        completed = subprocess.run(command, cwd=workdir, env=env, check=False)
    except OSError as exc:
        raise AdminAuthError(f"failed to launch gum-admin: {exc}") from exc
    return completed.returncode


def resolve_admin_tui_command() -> tuple[list[str], str | None]:
    explicit = os.environ.get("GUM_ADMIN_TUI_BIN")
    if explicit:
        return [explicit], None
    installed = shutil.which("gum-admin")
    if installed:
        return [installed], None

    repo_root = Path(__file__).resolve().parents[2]
    cargo_toml = repo_root / "Cargo.toml"
    crate_dir = repo_root / "crates" / "gum-admin"
    if cargo_toml.exists() and crate_dir.exists():
        return ["cargo", "run", "-q", "-p", "gum-admin", "--"], str(repo_root)

    raise AdminAuthError(
        "gum-admin binary not found; set GUM_ADMIN_TUI_BIN or run inside the Gum repo"
    )


def run_live_view(*, client: GumClient, run_id: str, interval_secs: float, log_lines: int, once: bool) -> int:
    while True:
        run = client.runs.get(run_id)
        logs = client.runs.logs(run_id)
        frame = render_live_frame(run, logs, log_lines=log_lines, interval_secs=interval_secs)
        sys.stdout.write("\x1b[2J\x1b[H")
        sys.stdout.write(frame)
        sys.stdout.flush()

        if once or run.status in TERMINAL_RUN_STATUSES:
            return 0

        try:
            time.sleep(interval_secs)
        except KeyboardInterrupt:
            return 0


def render_run_record(run: RunRecord) -> str:
    lines = [
        f"Run:      {run.id}",
        f"Job:      {display_job_name(run.job_id)}",
        f"Status:   {run.status}",
        f"Attempt:  {run.attempt}",
        f"Trigger:  {run.trigger_type or '--'}",
        f"Replay:   {run.replay_of or '--'}",
        f"Failure:  {run.failure_reason or '--'}",
        f"Waiting:  {run.waiting_reason or '--'}",
        f"Ready At: {run.retry_after_epoch_ms or '--'}",
    ]
    return "\n".join(lines)


def render_logs(logs: Iterable[LogLine], *, attempt_id: str | None = None) -> str:
    filtered = [log for log in logs if attempt_id is None or log.attempt_id == attempt_id]
    if not filtered:
        return "No logs found."
    return "\n".join(f"[{log.stream}] {log.message}" for log in filtered)


def render_run_table(runs: list[RunRecord]) -> str:
    if not runs:
        return "No runs found."
    lines = ["RUN ID               STATUS       JOB                  TRIGGER    DETAIL"]
    for run in runs:
        detail = run_detail_text(run)[:36]
        lines.append(
            f"{run.id:<20} {run.status:<12} {display_job_name(run.job_id):<20} {(run.trigger_type or '--'):<10} {detail}"
        )
    return "\n".join(lines)


def run_detail_text(run: RunRecord) -> str:
    if run.failure_reason:
        return run.failure_reason
    if run.waiting_reason:
        return run.waiting_reason
    if run.replay_of:
        return f"replay of {run.replay_of}"
    return "--"


def display_job_name(job_id: str) -> str:
    if job_id.startswith("job_"):
        return job_id[4:]
    return job_id


def render_runner_table(runners: list[RunnerStatus]) -> str:
    if not runners:
        return "No runners found."
    lines = ["RUNNERS", "ID                   CLASS       CPU       MEMORY       ACTIVE/MAX  HEARTBEAT(ms)"]
    for runner in runners:
        lines.append(
            f"{runner.id:<20} {runner.compute_class:<11} {runner.active_cpu_cores}/{runner.cpu_cores:<8} {runner.active_memory_mb}/{runner.memory_mb:<8} {runner.active_lease_count}/{runner.max_concurrent_leases:<9} {runner.last_heartbeat_at_epoch_ms}"
        )
    return "\n".join(lines)


def render_lease_table(leases: list[LeaseStatus]) -> str:
    if not leases:
        return "No active leases."
    lines = ["LEASES", "LEASE ID             RUN ID               RUNNER               EXPIRES(ms)      CANCEL"]
    for lease in leases:
        cancel = "yes" if lease.cancel_requested else "no"
        lines.append(
            f"{lease.lease_id:<20} {lease.run_id:<20} {lease.runner_id:<20} {lease.expires_at_epoch_ms:<16} {cancel}"
        )
    return "\n".join(lines)


def render_live_frame(run: RunRecord, logs: list[LogLine], *, log_lines: int, interval_secs: float) -> str:
    recent_logs = logs[-log_lines:] if log_lines > 0 else logs
    body = [
        "GUM LIVE",
        "",
        f"run:      {run.id}",
        f"job:      {run.job_id}",
        f"status:   {run.status}",
        f"attempt:  {run.attempt}",
        f"trigger:  {run.trigger_type or '--'}",
        f"replay:   {run.replay_of or '--'}",
        f"failure:  {run.failure_reason or '--'}",
        "",
        "LOGS",
        *[f"[{log.stream}] {log.message}" for log in recent_logs],
        "",
        f"refreshing every {interval_secs:.1f}s  ctrl+c to exit",
    ]
    return "\n".join(body) + "\n"


def admin_live_view(*, client: GumClient, interval_secs: float, once: bool) -> int:
    while True:
        runs = client.runs.list(admin=True)
        runners = client.admin.runners()
        leases = client.admin.leases()
        frame = render_admin_live_frame(
            runs=runs,
            runners=runners,
            leases=leases,
            interval_secs=interval_secs,
        )
        sys.stdout.write("\x1b[2J\x1b[H")
        sys.stdout.write(frame)
        sys.stdout.flush()

        if once:
            return 0

        try:
            time.sleep(interval_secs)
        except KeyboardInterrupt:
            return 0


def run_admin_console(*, client: GumClient, interval_secs: float) -> int:
    if curses is None:
        raise AdminAuthError("interactive console requires curses (not available on this platform)")
    state = AdminConsoleState()
    return curses.wrapper(lambda screen: _admin_console_loop(screen, client, interval_secs, state))


def _admin_console_loop(screen, client: GumClient, interval_secs: float, state: AdminConsoleState) -> int:
    init_console_colors()
    curses.curs_set(0)
    screen.nodelay(True)
    screen.timeout(max(100, int(interval_secs * 1000)))
    while True:
        try:
            snapshot = fetch_admin_snapshot(client, state)
        except GumAPIError as exc:
            state.message = str(exc)
            state.message_level = "error"
            snapshot = AdminSnapshot(runs=[], runners=[], leases=[], logs=[])
        draw_admin_console(screen, state, snapshot, interval_secs)
        key = screen.getch()
        if key == -1:
            continue
        if state.filter_mode:
            if handle_filter_key(state, key):
                continue
            if key == 27:
                state.filter_mode = False
                state.message = "Filter canceled."
                continue
        if key in (ord("q"),):
            return 0
        if key in (ord("1"),):
            state.view = "runs"
            state.selected_index = 0
        elif key in (ord("2"),):
            state.view = "runners"
            state.selected_index = 0
        elif key in (ord("3"),):
            state.view = "leases"
            state.selected_index = 0
        elif key in (ord("j"), curses.KEY_DOWN):
            move_selection(state, snapshot, 1)
        elif key in (ord("k"), curses.KEY_UP):
            move_selection(state, snapshot, -1)
        elif key == ord("/"):
            state.filter_mode = True
            state.message = "Type to filter runs. Enter applies. Esc cancels."
        elif key in (ord("c"),):
            if state.view == "runs":
                run = selected_run(snapshot.runs, state)
                if run is not None:
                    try:
                        client.runs.cancel(run.id)
                        state.message = f"Canceled {run.id}."
                    except GumAPIError as exc:
                        state.message = str(exc)
        elif key in (ord("r"),):
            if state.view == "runs":
                run = selected_run(snapshot.runs, state)
                if run is not None:
                    try:
                        replayed = client.runs.replay(run.id)
                        state.message = f"Replayed {replayed.id}."
                    except GumAPIError as exc:
                        state.message = str(exc)
        elif key in (10, 13, curses.KEY_ENTER):
            state.message = "Selected item shown in detail pane."


@dataclass
class AdminSnapshot:
    runs: list[RunRecord]
    runners: list[RunnerStatus]
    leases: list[LeaseStatus]
    logs: list[LogLine]


def fetch_admin_snapshot(client: GumClient, state: AdminConsoleState) -> AdminSnapshot:
    runs = filter_runs(client.runs.list(admin=True), state.filter_query)
    runners = client.admin.runners()
    leases = client.admin.leases()
    logs: list[LogLine] = []
    run = selected_run(runs, state)
    if run is not None:
        logs = client.runs.logs(run.id)
    clamp_selection(state, runs, runners, leases)
    return AdminSnapshot(runs=runs, runners=runners, leases=leases, logs=logs)


def filter_runs(runs: list[RunRecord], query: str) -> list[RunRecord]:
    query = query.strip().lower()
    if not query:
        return runs
    return [
        run
        for run in runs
        if query in run.id.lower()
        or query in run.job_id.lower()
        or query in run.status.lower()
        or query in (run.trigger_type or "").lower()
    ]


def selected_run(runs: list[RunRecord], state: AdminConsoleState) -> RunRecord | None:
    if not runs:
        return None
    if state.selected_index < 0:
        state.selected_index = 0
    if state.selected_index >= len(runs):
        state.selected_index = len(runs) - 1
    return runs[state.selected_index]


def clamp_selection(
    state: AdminConsoleState,
    runs: list[RunRecord],
    runners: list[RunnerStatus],
    leases: list[LeaseStatus],
) -> None:
    items = {
        "runs": len(runs),
        "runners": len(runners),
        "leases": len(leases),
    }[state.view]
    if items == 0:
        state.selected_index = 0
        return
    state.selected_index = max(0, min(state.selected_index, items - 1))


def move_selection(state: AdminConsoleState, snapshot: AdminSnapshot, delta: int) -> None:
    items = {
        "runs": len(snapshot.runs),
        "runners": len(snapshot.runners),
        "leases": len(snapshot.leases),
    }[state.view]
    if items == 0:
        state.selected_index = 0
        return
    state.selected_index = (state.selected_index + delta) % items


def handle_filter_key(state: AdminConsoleState, key: int) -> bool:
    if key in (10, 13, curses.KEY_ENTER):
        state.filter_mode = False
        state.message = f'Run filter: "{state.filter_query or "all"}"'
        return True
    if key in (curses.KEY_BACKSPACE, 127, 8):
        state.filter_query = state.filter_query[:-1]
        return True
    if 32 <= key <= 126:
        state.filter_query += chr(key)
        return True
    return False


def draw_admin_console(screen, state: AdminConsoleState, snapshot: AdminSnapshot, interval_secs: float) -> None:
    screen.erase()
    height, width = screen.getmaxyx()
    status_line = render_admin_header(snapshot)
    screen.addnstr(0, 0, status_line, width - 1, color_attr("header"))
    screen.hline(1, 0, curses.ACS_HLINE, width)
    screen.addnstr(2, 0, render_view_tabs(state.view), width - 1, color_attr("tabs"))
    if state.filter_mode:
        screen.addnstr(3, 0, f"Filter: {state.filter_query}", width - 1, color_attr("accent"))
    elif state.message:
        screen.addnstr(3, 0, state.message, width - 1, color_attr("message", state.message_level))

    top_start = 5
    top_height = max(10, height // 2)
    left_width = max(48, width // 2)
    draw_boxed_panel(
        screen,
        start_y=top_start,
        start_x=0,
        width=left_width,
        height=top_height - top_start,
        title=panel_title(state.view),
        lines=render_primary_panel(state, snapshot),
    )
    draw_boxed_panel(
        screen,
        start_y=top_start,
        start_x=left_width + 1,
        width=width - left_width - 1,
        height=top_height - top_start,
        title="DETAIL",
        lines=render_detail_panel(state, snapshot),
    )
    draw_boxed_panel(
        screen,
        start_y=top_height + 1,
        start_x=0,
        width=width,
        height=height - top_height - 3,
        title="LOGS",
        lines=render_logs_panel(snapshot.logs),
    )
    footer = "j/k move  / filter  enter inspect  c cancel  r replay  1 runs  2 runners  3 leases  q quit"
    screen.addnstr(height - 1, 0, footer[: width - 1], width - 1, color_attr("footer"))
    screen.refresh()


def render_admin_header(snapshot: AdminSnapshot) -> str:
    queued = sum(1 for run in snapshot.runs if run.status == "queued")
    running = sum(1 for run in snapshot.runs if run.status == "running")
    failed = sum(1 for run in snapshot.runs if run.status in RUN_FAILURE_STATUSES)
    return (
        f"GUM ADMIN  queued: {queued}   running: {running}   failed: {failed}   "
        f"runners: {len(snapshot.runners)}   active leases: {len(snapshot.leases)}"
    )


def render_view_tabs(active_view: str) -> str:
    parts: list[str] = []
    for index, view in enumerate(CONSOLE_VIEWS, start=1):
        label = f"{index}:{view}"
        if view == active_view:
            label = f"[{label}]"
        parts.append(label)
    return "  ".join(parts)


def render_primary_panel(state: AdminConsoleState, snapshot: AdminSnapshot) -> list[str]:
    if state.view == "runs":
        return render_runs_panel(snapshot.runs, state.selected_index)
    if state.view == "runners":
        return render_runners_panel(snapshot.runners, state.selected_index)
    return render_leases_panel(snapshot.leases, state.selected_index)


def render_runs_panel(runs: list[RunRecord], selected_index: int) -> list[str]:
    lines = ["status   job                  run id               attempt  trigger"]
    if not runs:
        return lines + ["No runs found."]
    for index, run in enumerate(runs[:20]):
        marker = ">" if index == selected_index else " "
        symbol = status_symbol(run.status)
        lines.append(
            f"{marker} {symbol:<2} {run.job_id:<20} {run.id:<20} {run.attempt:<8} {(run.trigger_type or '--'):<10}"
        )
    return lines


def render_runners_panel(runners: list[RunnerStatus], selected_index: int) -> list[str]:
    lines = ["id                   class       cpu       memory      active/max  heartbeat(ms)"]
    if not runners:
        return lines + ["No runners found."]
    for index, runner in enumerate(runners[:20]):
        marker = ">" if index == selected_index else " "
        lines.append(
            f"{marker} {runner.id:<20} {runner.compute_class:<11} {runner.active_cpu_cores}/{runner.cpu_cores:<8} {runner.active_memory_mb}/{runner.memory_mb:<8} {runner.active_lease_count}/{runner.max_concurrent_leases:<9} {runner.last_heartbeat_at_epoch_ms}"
        )
    return lines


def render_leases_panel(leases: list[LeaseStatus], selected_index: int) -> list[str]:
    lines = ["lease id             run id               runner               cancel"]
    if not leases:
        return lines + ["No active leases."]
    for index, lease in enumerate(leases[:20]):
        marker = ">" if index == selected_index else " "
        cancel = "yes" if lease.cancel_requested else "no"
        lines.append(
            f"{marker} {lease.lease_id:<20} {lease.run_id:<20} {lease.runner_id:<20} {cancel:<6}"
        )
    return lines


def render_detail_panel(state: AdminConsoleState, snapshot: AdminSnapshot) -> list[str]:
    if state.view == "runs":
        run = selected_run(snapshot.runs, state)
        if run is None:
            return ["No run selected."]
        return [
            f"run:      {run.id}",
            f"job:      {run.job_id}",
            f"status:   {status_symbol(run.status)} {run.status}",
            f"attempt:  {run.attempt}",
            f"trigger:  {run.trigger_type or '--'}",
            f"replay:   {run.replay_of or '--'}",
            f"failure:  {run.failure_reason or '--'}",
        ]
    if state.view == "runners":
        if not snapshot.runners:
            return ["No runner selected."]
        runner = snapshot.runners[state.selected_index]
        return [
            f"runner:   {runner.id}",
            f"class:    {runner.compute_class}",
            f"cpu:      {runner.active_cpu_cores}/{runner.cpu_cores} cores",
            f"memory:   {runner.active_memory_mb}/{runner.memory_mb} MB",
            f"active:   {runner.active_lease_count}/{runner.max_concurrent_leases}",
            f"seen:     {runner.last_heartbeat_at_epoch_ms}",
        ]
    if not snapshot.leases:
        return ["No lease selected."]
    lease = snapshot.leases[state.selected_index]
    return [
        f"lease:    {lease.lease_id}",
        f"run:      {lease.run_id}",
        f"attempt:  {lease.attempt_id}",
        f"runner:   {lease.runner_id}",
        f"expires:  {lease.expires_at_epoch_ms}",
        f"cancel:   {'yes' if lease.cancel_requested else 'no'}",
    ]


def render_logs_panel(logs: list[LogLine]) -> list[str]:
    lines: list[str] = []
    if not logs:
        return ["No logs for selected run."]
    for log in logs[-12:]:
        lines.append(f"[{log.stream}] {log.message}")
    return lines


def draw_boxed_panel(screen, *, start_y: int, start_x: int, width: int, height: int, title: str, lines: list[str]) -> None:
    if width <= 4 or height <= 2:
        return
    bottom = start_y + height - 1
    right = start_x + width - 1
    screen.addch(start_y, start_x, curses.ACS_ULCORNER)
    screen.hline(start_y, start_x + 1, curses.ACS_HLINE, max(0, width - 2))
    screen.addch(start_y, right, curses.ACS_URCORNER)
    screen.vline(start_y + 1, start_x, curses.ACS_VLINE, max(0, height - 2))
    screen.vline(start_y + 1, right, curses.ACS_VLINE, max(0, height - 2))
    screen.addch(bottom, start_x, curses.ACS_LLCORNER)
    screen.hline(bottom, start_x + 1, curses.ACS_HLINE, max(0, width - 2))
    screen.addch(bottom, right, curses.ACS_LRCORNER)
    screen.addnstr(start_y, start_x + 2, f" {title} ", max(1, width - 4), color_attr("panel_title"))
    for offset, line in enumerate(lines[: max(0, height - 2)]):
        screen.addnstr(start_y + 1 + offset, start_x + 1, line, max(1, width - 2))


def panel_title(view: str) -> str:
    return {
        "runs": "RUNS",
        "runners": "RUNNERS",
        "leases": "LEASES",
    }[view]


def status_symbol(status: str) -> str:
    return STATUS_SYMBOLS.get(status, "?")


def init_console_colors() -> None:
    if not curses.has_colors():
        return
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_WHITE, -1)
    curses.init_pair(2, curses.COLOR_CYAN, -1)
    curses.init_pair(3, curses.COLOR_YELLOW, -1)
    curses.init_pair(4, curses.COLOR_RED, -1)
    curses.init_pair(5, curses.COLOR_GREEN, -1)


def color_attr(kind: str, level: str | None = None) -> int:
    if not curses.has_colors():
        return curses.A_NORMAL
    if kind == "header":
        return curses.color_pair(2) | curses.A_BOLD
    if kind == "tabs":
        return curses.color_pair(1) | curses.A_BOLD
    if kind == "panel_title":
        return curses.color_pair(2) | curses.A_BOLD
    if kind == "footer":
        return curses.color_pair(1)
    if kind == "accent":
        return curses.color_pair(3) | curses.A_BOLD
    if kind == "message":
        if level == "error":
            return curses.color_pair(4) | curses.A_BOLD
        return curses.color_pair(5) | curses.A_BOLD
    return curses.A_NORMAL


def render_admin_live_frame(
    *, runs: list[RunRecord], runners: list[RunnerStatus], leases: list[LeaseStatus], interval_secs: float
) -> str:
    queued = sum(1 for run in runs if run.status == "queued")
    running = sum(1 for run in runs if run.status == "running")
    failed = sum(1 for run in runs if run.status in {"failed", "timed_out"})
    header = (
        f"GUM ADMIN  queued: {queued}   running: {running}   failed: {failed}   "
        f"runners: {len(runners)}   active leases: {len(leases)}"
    )
    body = [
        header,
        "",
        render_run_table(runs[:12]),
        "",
        render_runner_table(runners),
        "",
        render_lease_table(leases),
        "",
        f"refreshing every {interval_secs:.1f}s  ctrl+c to exit",
    ]
    return "\n".join(body) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())
