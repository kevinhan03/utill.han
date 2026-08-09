"""Thin Google Sheets API wrapper.

Everything above this module (schema.py, accounts.py, posts.py) talks to
the `SheetsAPI` protocol, not to google-api-python-client directly, so
the rest of the codebase is testable without network access or the
Google client library installed.
"""

from __future__ import annotations

import json
from typing import Protocol

from benchmark.config import Config


class SheetsAPI(Protocol):
    """Minimal surface area needed by this project."""

    def get_values(self, a1_range: str) -> list[list[str]]:
        """Return raw cell values for a range. Ragged rows are possible."""
        ...

    def update_values(self, a1_range: str, values: list[list[object]]) -> None:
        """Overwrite cells in a range (USER_ENTERED, so formulas in
        untouched cells elsewhere on the row are preserved)."""
        ...

    def append_row(self, sheet_name: str, values: list[object]) -> None:
        """Append a single row to the end of a sheet's used range."""
        ...


class GoogleSheetsAPI:
    """Real implementation, backed by the Sheets API v4."""

    def __init__(self, config: Config):
        # Imported lazily so the rest of the package works without these
        # deps installed (e.g. in unit tests / offline environments).
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        if config.google_credentials_json:
            info = json.loads(config.google_credentials_json)
            creds = service_account.Credentials.from_service_account_info(info, scopes=scopes)
        else:
            creds = service_account.Credentials.from_service_account_file(
                config.google_credentials_path, scopes=scopes
            )

        self._service = build("sheets", "v4", credentials=creds, cache_discovery=False)
        self._spreadsheet_id = config.spreadsheet_id

    def get_values(self, a1_range: str) -> list[list[str]]:
        resp = (
            self._service.spreadsheets()
            .values()
            .get(spreadsheetId=self._spreadsheet_id, range=a1_range)
            .execute()
        )
        return resp.get("values", [])

    def update_values(self, a1_range: str, values: list[list[object]]) -> None:
        self._service.spreadsheets().values().update(
            spreadsheetId=self._spreadsheet_id,
            range=a1_range,
            valueInputOption="USER_ENTERED",
            body={"values": values},
        ).execute()

    def append_row(self, sheet_name: str, values: list[object]) -> None:
        self._service.spreadsheets().values().append(
            spreadsheetId=self._spreadsheet_id,
            range=f"'{sheet_name}'!A1",
            valueInputOption="USER_ENTERED",
            insertDataOption="INSERT_ROWS",
            body={"values": [values]},
        ).execute()


def build_sheets_api(config: Config) -> SheetsAPI:
    return GoogleSheetsAPI(config)
