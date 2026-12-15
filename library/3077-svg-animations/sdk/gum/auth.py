from __future__ import annotations

import os
import shutil
import subprocess
import json
from pathlib import Path


class AdminAuthError(RuntimeError):
    pass


class UserAuthError(RuntimeError):
    pass


def default_admin_key() -> str | None:
    return os.environ.get("GUM_ADMIN_KEY")


def default_api_key() -> str | None:
    value = os.environ.get("GUM_API_KEY")
    if value:
        return value
    return load_stored_api_key()


def default_access_token() -> str | None:
    value = os.environ.get("GUM_ACCESS_TOKEN")
    if value:
        return value
    return load_stored_access_token()


def default_current_project_id() -> str | None:
    value = os.environ.get("GUM_PROJECT_ID")
    if value:
        return value
    return load_stored_current_project_id()


def default_api_base_url(default_base_url: str) -> str:
    value = os.environ.get("GUM_API_BASE_URL")
    if value:
        return value
    profile = _load_profile()
    stored = profile.get("api_base_url")
    if isinstance(stored, str) and stored.strip():
        return stored.strip()
    return default_base_url


def store_api_credentials(api_key: str, *, api_base_url: str | None = None) -> None:
    normalized_key = api_key.strip()
    if not normalized_key:
        raise UserAuthError("api key cannot be empty")
    profile = _load_profile()
    profile["api_key"] = normalized_key
    profile.pop("access_token", None)
    profile.pop("refresh_token", None)
    profile.pop("user_id", None)
    profile.pop("github_login", None)
    if api_base_url is not None and api_base_url.strip():
        profile["api_base_url"] = api_base_url.strip()
    _store_profile(profile)


def store_user_session(
    access_token: str,
    *,
    refresh_token: str,
    user_id: str,
    github_login: str,
    current_project_id: str | None = None,
    api_base_url: str | None = None,
) -> None:
    normalized_access_token = access_token.strip()
    normalized_refresh_token = refresh_token.strip()
    if not normalized_access_token:
        raise UserAuthError("access token cannot be empty")
    if not normalized_refresh_token:
        raise UserAuthError("refresh token cannot be empty")
    profile = _load_profile()
    profile["access_token"] = normalized_access_token
    profile["refresh_token"] = normalized_refresh_token
    profile["user_id"] = user_id.strip()
    profile["github_login"] = github_login.strip()
    profile.pop("api_key", None)
    if current_project_id and current_project_id.strip():
        profile["current_project_id"] = current_project_id.strip()
    else:
        profile.pop("current_project_id", None)
    if api_base_url is not None and api_base_url.strip():
        profile["api_base_url"] = api_base_url.strip()
    _store_profile(profile)


def set_current_project_id(project_id: str | None) -> None:
    profile = _load_profile()
    if project_id and project_id.strip():
        profile["current_project_id"] = project_id.strip()
    else:
        profile.pop("current_project_id", None)
    _store_profile(profile)


def clear_api_credentials() -> bool:
    profile = _load_profile()
    removable_keys = {
        "api_key",
        "access_token",
        "refresh_token",
        "user_id",
        "github_login",
        "current_project_id",
    }
    had_credentials = any(key in profile for key in removable_keys)
    if not had_credentials:
        return False
    for key in removable_keys:
        profile.pop(key, None)
    _store_profile(profile)
    return True


def store_admin_key(admin_key: str, passphrase: str) -> None:
    if not admin_key:
        raise AdminAuthError("admin key cannot be empty")
    if not passphrase:
        raise AdminAuthError("passphrase cannot be empty")

    openssl = _openssl_path()
    credentials_path = admin_credentials_path()
    credentials_path.parent.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "GUM_ADMIN_PASSPHRASE": passphrase}
    result = subprocess.run(
        [
            openssl,
            "enc",
            "-aes-256-cbc",
            "-pbkdf2",
            "-salt",
            "-pass",
            "env:GUM_ADMIN_PASSPHRASE",
            "-out",
            str(credentials_path),
        ],
        input=admin_key.encode("utf-8"),
        capture_output=True,
        env=env,
        check=False,
    )
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise AdminAuthError(f"failed to store admin key: {stderr or 'openssl error'}")
    credentials_path.chmod(0o600)


def load_admin_key(passphrase: str) -> str:
    if not passphrase:
        raise AdminAuthError("passphrase cannot be empty")
    credentials_path = admin_credentials_path()
    if not credentials_path.exists():
        raise AdminAuthError("no stored admin credentials; run `gum admin login` first")

    openssl = _openssl_path()
    env = {**os.environ, "GUM_ADMIN_PASSPHRASE": passphrase}
    result = subprocess.run(
        [
            openssl,
            "enc",
            "-d",
            "-aes-256-cbc",
            "-pbkdf2",
            "-pass",
            "env:GUM_ADMIN_PASSPHRASE",
            "-in",
            str(credentials_path),
        ],
        capture_output=True,
        env=env,
        check=False,
    )
    if result.returncode != 0:
        raise AdminAuthError("invalid passphrase")

    admin_key = result.stdout.decode("utf-8", errors="strict").strip()
    if not admin_key:
        raise AdminAuthError("stored admin key is empty")
    return admin_key


def clear_admin_key() -> bool:
    credentials_path = admin_credentials_path()
    if credentials_path.exists():
        credentials_path.unlink()
        return True
    return False


def admin_credentials_path() -> Path:
    return gum_config_root() / "admin.enc"


def gum_config_root() -> Path:
    root = os.environ.get("GUM_HOME")
    if root:
        return Path(root).expanduser()
    return Path.home() / ".config" / "gum"


def _openssl_path() -> str:
    openssl = shutil.which("openssl")
    if openssl is None:
        raise AdminAuthError("openssl is required for admin credential storage")
    return openssl


def profile_path() -> Path:
    return gum_config_root() / "profile.json"


def _load_profile() -> dict[str, object]:
    path = profile_path()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise UserAuthError("stored user profile is invalid JSON") from exc
    if not isinstance(data, dict):
        raise UserAuthError("stored user profile is invalid")
    return data


def _store_profile(profile: dict[str, object]) -> None:
    path = profile_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
    path.chmod(0o600)


def load_stored_api_key() -> str | None:
    profile = _load_profile()
    value = profile.get("api_key")
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def load_stored_access_token() -> str | None:
    profile = _load_profile()
    value = profile.get("access_token")
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def load_stored_current_project_id() -> str | None:
    profile = _load_profile()
    value = profile.get("current_project_id")
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None
