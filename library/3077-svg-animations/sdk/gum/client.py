from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any
from urllib import error, request

from .auth import (
    default_access_token,
    default_admin_key,
    default_api_base_url,
    default_api_key,
    default_current_project_id,
)


DEFAULT_API_BASE_URL = "https://api.gum.cloud"


class GumAPIError(RuntimeError):
    pass


@dataclass(slots=True)
class DeviceAuthStart:
    device_code: str
    user_code: str
    verification_uri: str
    expires_in_secs: int
    interval_secs: int


@dataclass(slots=True)
class DeviceAuthPoll:
    status: str
    access_token: str | None = None
    refresh_token: str | None = None
    user_id: str | None = None
    github_login: str | None = None
    current_project_id: str | None = None
    interval_secs: int | None = None


@dataclass(slots=True)
class RunRef:
    id: str
    status: str
    deduped: bool = False


@dataclass(slots=True)
class JobRef:
    run_id: str
    job_id: str
    enabled: bool


@dataclass(slots=True)
class BackfillRef:
    id: str
    status: str
    enqueued: int | None = None


@dataclass(slots=True)
class RunRecord:
    id: str
    job_id: str
    status: str
    attempt: int
    trigger_type: str | None = None
    failure_reason: str | None = None
    failure_class: str | None = None
    retry_after_epoch_ms: int | None = None
    waiting_reason: str | None = None
    replay_of: str | None = None


@dataclass(slots=True)
class LogLine:
    attempt_id: str
    stream: str
    message: str


@dataclass(slots=True)
class DeployRef:
    id: str
    registered_jobs: int


@dataclass(slots=True)
class DeployPrepareRef:
    id: str
    status: str


@dataclass(slots=True)
class RunnerStatus:
    id: str
    compute_class: str
    cpu_cores: int
    memory_mb: int
    active_cpu_cores: int
    active_memory_mb: int
    max_concurrent_leases: int
    last_heartbeat_at_epoch_ms: int
    active_lease_count: int


@dataclass(slots=True)
class LeaseStatus:
    lease_id: str
    run_id: str
    attempt_id: str
    runner_id: str
    expires_at_epoch_ms: int
    cancel_requested: bool


@dataclass(slots=True)
class ConcurrencyStatus:
    job_id: str
    job_name: str
    concurrency_limit: int
    active_count: int
    queued_count: int
    active_run_ids: list[str]
    queued_run_ids: list[str]


@dataclass(slots=True)
class SecretMetadata:
    project_id: str
    environment: str
    name: str
    backend: str
    updated_at_epoch_ms: int
    last_used_at_epoch_ms: int | None = None


@dataclass(slots=True)
class ProjectMembership:
    project_id: str
    role: str


@dataclass(slots=True)
class ProjectApiKey:
    id: str
    project_id: str
    name: str
    created_at_epoch_ms: int
    last_used_at_epoch_ms: int | None = None
    created_by_user_id: str | None = None
    revoked_at_epoch_ms: int | None = None


@dataclass(slots=True)
class CreatedProjectApiKey:
    api_key: str
    metadata: ProjectApiKey


class RunsAPI:
    def __init__(self, client: "GumClient") -> None:
        self._client = client

    def get(self, run_id: str) -> RunRecord:
        body = self._client._request("GET", f"/v1/runs/{run_id}")
        return _run_record_from_payload(body)

    def replay(self, run_id: str) -> RunRef:
        body = self._client._request("POST", f"/v1/runs/{run_id}/replay")
        return _run_ref_from_payload(body)

    def cancel(self, run_id: str) -> RunRef:
        body = self._client._request("POST", f"/v1/runs/{run_id}/cancel", {"reason": None})
        return _run_ref_from_payload(body)

    def cancel_job(self, run_id: str) -> JobRef:
        body = self._client._request("POST", f"/v1/runs/{run_id}/cancel-job")
        return _job_ref_from_payload(body)

    def logs(self, run_id: str) -> list[LogLine]:
        body = self._client._request("GET", f"/v1/runs/{run_id}/logs")
        return [_log_line_from_payload(item) for item in body]

    def list(self, *, admin: bool = False) -> list[RunRecord]:
        if admin:
            body = self._client._request("GET", "/internal/admin/runs", use_admin_auth=True)
        else:
            body = self._client._request("GET", "/v1/runs")
        return [_run_record_from_payload(item) for item in body.get("runs", [])]


class AdminAPI:
    def __init__(self, client: "GumClient") -> None:
        self._client = client

    def runners(self) -> list[RunnerStatus]:
        body = self._client._request("GET", "/internal/admin/runners", use_admin_auth=True)
        return [_runner_status_from_payload(item) for item in body.get("runners", [])]

    def leases(self) -> list[LeaseStatus]:
        body = self._client._request("GET", "/internal/admin/leases", use_admin_auth=True)
        return [_lease_status_from_payload(item) for item in body.get("leases", [])]

    def concurrency(self) -> list[ConcurrencyStatus]:
        body = self._client._request("GET", "/internal/admin/concurrency", use_admin_auth=True)
        return [_concurrency_status_from_payload(item) for item in body.get("concurrency", [])]


class SecretsAPI:
    def __init__(self, client: "GumClient") -> None:
        self._client = client

    def set(self, name: str, value: str, *, environment: str | None = None) -> SecretMetadata:
        body = self._client._request(
            "POST",
            "/v1/secrets",
            {
                "name": name,
                "value": value,
                "environment": environment,
            },
        )
        return _secret_metadata_from_payload(body)

    def list(self, *, environment: str | None = None) -> list[SecretMetadata]:
        path = "/v1/secrets"
        if environment:
            path = f"{path}?environment={environment}"
        body = self._client._request("GET", path)
        return [_secret_metadata_from_payload(item) for item in body.get("secrets", [])]

    def delete(self, name: str, *, environment: str | None = None) -> bool:
        path = f"/v1/secrets/{name}"
        if environment:
            path = f"{path}?environment={environment}"
        self._client._request("DELETE", path)
        return True


class AuthAPI:
    def __init__(self, client: "GumClient") -> None:
        self._client = client

    def start_device(self) -> DeviceAuthStart:
        body = self._client._request("POST", "/v1/auth/device/start", None)
        return DeviceAuthStart(
            device_code=body["device_code"],
            user_code=body["user_code"],
            verification_uri=body["verification_uri"],
            expires_in_secs=body["expires_in_secs"],
            interval_secs=body["interval_secs"],
        )

    def poll_device(self, device_code: str) -> DeviceAuthPoll:
        body = self._client._request(
            "POST",
            "/v1/auth/device/poll",
            {"device_code": device_code},
        )
        return DeviceAuthPoll(
            status=body["status"],
            access_token=body.get("access_token"),
            refresh_token=body.get("refresh_token"),
            user_id=body.get("user_id"),
            github_login=body.get("github_login"),
            current_project_id=body.get("current_project_id"),
            interval_secs=body.get("interval_secs"),
        )


class ProjectsAPI:
    def __init__(self, client: "GumClient") -> None:
        self._client = client

    def list(self) -> list[ProjectMembership]:
        body = self._client._request("GET", "/v1/projects")
        return [
            ProjectMembership(
                project_id=item["project_id"],
                role=item["role"],
            )
            for item in body.get("projects", [])
        ]


class ProjectApiKeysAPI:
    def __init__(self, client: "GumClient") -> None:
        self._client = client

    def create(self, name: str) -> CreatedProjectApiKey:
        body = self._client._request("POST", "/v1/project-api-keys", {"name": name})
        return CreatedProjectApiKey(
            api_key=body["api_key"],
            metadata=_project_api_key_from_payload(body),
        )

    def list(self) -> list[ProjectApiKey]:
        body = self._client._request("GET", "/v1/project-api-keys")
        return [_project_api_key_from_payload(item) for item in body.get("api_keys", [])]

    def revoke(self, key_id: str) -> bool:
        self._client._request("DELETE", f"/v1/project-api-keys/{key_id}")
        return True


@dataclass(slots=True)
class GumClient:
    base_url: str
    api_key: str | None = None
    access_token: str | None = None
    current_project_id: str | None = None
    admin_key: str | None = None
    timeout_secs: float = 30.0

    @property
    def runs(self) -> RunsAPI:
        return RunsAPI(self)

    @property
    def admin(self) -> AdminAPI:
        return AdminAPI(self)

    @property
    def secrets(self) -> SecretsAPI:
        return SecretsAPI(self)

    @property
    def auth(self) -> AuthAPI:
        return AuthAPI(self)

    @property
    def projects(self) -> ProjectsAPI:
        return ProjectsAPI(self)

    @property
    def project_api_keys(self) -> ProjectApiKeysAPI:
        return ProjectApiKeysAPI(self)

    def enqueue(self, job_id: str, payload: dict[str, Any], *, delay: str | None = None) -> RunRef:
        request_body: dict[str, Any] = {"input": payload}
        if delay is not None:
            request_body["delay"] = delay
        body = self._request("POST", f"/v1/jobs/{job_id}/runs", request_body)
        return _run_ref_from_payload(body)

    def register_deploy(self, payload: dict[str, Any]) -> DeployRef:
        body = self._request("POST", "/v1/deploys", payload)
        return DeployRef(
            id=body["id"],
            registered_jobs=body.get("registered_jobs", 0),
        )

    def prepare_deploy_runtime(self, deploy_id: str) -> DeployPrepareRef:
        body = self._request("POST", f"/v1/deploys/{deploy_id}/prepare-runtime")
        return DeployPrepareRef(
            id=body["id"],
            status=body["status"],
        )

    def backfill(self, job_id: str, items: list[dict[str, Any]]) -> BackfillRef:
        raise GumAPIError(
            f"backfill for {job_id} is not implemented yet; slice 1 only supports deploy, enqueue, run, logs, and replay"
        )

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        *,
        use_admin_auth: bool = False,
    ) -> Any:
        url = f"{self.base_url.rstrip('/')}{path}"
        headers = {"Accept": "application/json"}
        token = self.admin_key if use_admin_auth else (self.access_token or self.api_key or self.admin_key)
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if not use_admin_auth and self.access_token and self.current_project_id:
            headers["X-Gum-Project-Id"] = self.current_project_id

        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")

        req = request.Request(url, data=data, headers=headers, method=method)
        try:
            with request.urlopen(req, timeout=self.timeout_secs) as resp:
                raw = resp.read()
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise GumAPIError(f"{method} {path} failed: {exc.code} {detail}") from exc
        except error.URLError as exc:
            raise GumAPIError(f"{method} {path} failed: {exc.reason}") from exc

        if not raw:
            return None
        return json.loads(raw.decode("utf-8"))


def default_client() -> GumClient:
    return GumClient(
        base_url=default_api_base_url(DEFAULT_API_BASE_URL),
        api_key=default_api_key(),
        access_token=default_access_token(),
        current_project_id=default_current_project_id(),
        admin_key=default_admin_key(),
    )


def _run_ref_from_payload(payload: dict[str, Any]) -> RunRef:
    return RunRef(
        id=payload["id"],
        status=payload.get("status", "queued"),
        deduped=payload.get("deduped", False),
    )


def _job_ref_from_payload(payload: dict[str, Any]) -> JobRef:
    return JobRef(
        run_id=payload["run_id"],
        job_id=payload["job_id"],
        enabled=payload.get("enabled", True),
    )


def _run_record_from_payload(payload: dict[str, Any]) -> RunRecord:
    return RunRecord(
        id=payload["id"],
        job_id=payload["job_id"],
        status=payload["status"],
        attempt=payload.get("attempt", 1),
        trigger_type=payload.get("trigger_type"),
        failure_reason=payload.get("failure_reason"),
        failure_class=payload.get("failure_class"),
        retry_after_epoch_ms=payload.get("retry_after_epoch_ms"),
        waiting_reason=payload.get("waiting_reason"),
        replay_of=payload.get("replay_of"),
    )


def _log_line_from_payload(payload: dict[str, Any]) -> LogLine:
    return LogLine(
        attempt_id=payload["attempt_id"],
        stream=payload["stream"],
        message=payload["message"],
    )


def _runner_status_from_payload(payload: dict[str, Any]) -> RunnerStatus:
    return RunnerStatus(
        id=payload["id"],
        compute_class=payload["compute_class"],
        cpu_cores=payload.get("cpu_cores", 1),
        memory_mb=payload.get("memory_mb", 1024),
        active_cpu_cores=payload.get("active_cpu_cores", 0),
        active_memory_mb=payload.get("active_memory_mb", 0),
        max_concurrent_leases=payload["max_concurrent_leases"],
        last_heartbeat_at_epoch_ms=payload["last_heartbeat_at_epoch_ms"],
        active_lease_count=payload["active_lease_count"],
    )


def _lease_status_from_payload(payload: dict[str, Any]) -> LeaseStatus:
    return LeaseStatus(
        lease_id=payload["lease_id"],
        run_id=payload["run_id"],
        attempt_id=payload["attempt_id"],
        runner_id=payload["runner_id"],
        expires_at_epoch_ms=payload["expires_at_epoch_ms"],
        cancel_requested=payload["cancel_requested"],
    )


def _concurrency_status_from_payload(payload: dict[str, Any]) -> ConcurrencyStatus:
    return ConcurrencyStatus(
        job_id=payload["job_id"],
        job_name=payload["job_name"],
        concurrency_limit=payload["concurrency_limit"],
        active_count=payload["active_count"],
        queued_count=payload["queued_count"],
        active_run_ids=list(payload.get("active_run_ids", [])),
        queued_run_ids=list(payload.get("queued_run_ids", [])),
    )


def _secret_metadata_from_payload(payload: dict[str, Any]) -> SecretMetadata:
    return SecretMetadata(
        project_id=payload["project_id"],
        environment=payload["environment"],
        name=payload["name"],
        backend=payload["backend"],
        updated_at_epoch_ms=payload["updated_at_epoch_ms"],
        last_used_at_epoch_ms=payload.get("last_used_at_epoch_ms"),
    )


def _project_api_key_from_payload(payload: dict[str, Any]) -> ProjectApiKey:
    metadata = payload.get("metadata")
    source = metadata if isinstance(metadata, dict) else payload
    return ProjectApiKey(
        id=source["id"],
        project_id=source["project_id"],
        name=source["name"],
        created_at_epoch_ms=source["created_at_epoch_ms"],
        last_used_at_epoch_ms=source.get("last_used_at_epoch_ms"),
        created_by_user_id=source.get("created_by_user_id"),
        revoked_at_epoch_ms=source.get("revoked_at_epoch_ms"),
    )
