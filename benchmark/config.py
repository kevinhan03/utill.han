"""Environment/config loading. No secrets ever live in code."""

from __future__ import annotations

import os
from dataclasses import dataclass

_ENV_LOADED = False


def _load_dotenv_once() -> None:
    """Minimal .env loader so we don't need a python-dotenv dependency.

    Only sets variables that aren't already present in the environment,
    so real env vars always win over the .env file.
    """
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True

    dotenv_path = os.path.join(os.getcwd(), ".env")
    if not os.path.exists(dotenv_path):
        return

    with open(dotenv_path, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)


class ConfigError(RuntimeError):
    """Raised when required configuration is missing."""


@dataclass(frozen=True)
class Config:
    spreadsheet_id: str
    google_credentials_path: str | None
    google_credentials_json: str | None

    accounts_sheet_name: str = "Accounts"
    posts_sheet_name: str = "Posts"


def load_config() -> Config:
    _load_dotenv_once()

    spreadsheet_id = os.environ.get("BENCHMARK_SPREADSHEET_ID")
    if not spreadsheet_id:
        raise ConfigError(
            "BENCHMARK_SPREADSHEET_ID is not set. Set it to "
            "1fqdp2v1ljgNx-p95hCdt4qRxcaxaLa-XjGqp-TD3nDQ (the existing "
            "'패션 매거진 콘텐츠 벤치마크' sheet) in your environment or .env file."
        )

    creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    creds_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    if not creds_path and not creds_json:
        raise ConfigError(
            "No Google credentials found. Set GOOGLE_APPLICATION_CREDENTIALS "
            "to a service-account JSON key file path, or GOOGLE_SERVICE_ACCOUNT_JSON "
            "to the inline JSON key content. See docs/SETUP.md."
        )

    return Config(
        spreadsheet_id=spreadsheet_id,
        google_credentials_path=creds_path,
        google_credentials_json=creds_json,
        accounts_sheet_name=os.environ.get("BENCHMARK_ACCOUNTS_SHEET", "Accounts"),
        posts_sheet_name=os.environ.get("BENCHMARK_POSTS_SHEET", "Posts"),
    )
