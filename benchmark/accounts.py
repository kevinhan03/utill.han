"""Accounts tab: find-or-create by username, per the dedup spec."""

from __future__ import annotations

from dataclasses import dataclass

from benchmark.config import Config
from benchmark.fields import ACCOUNTS_FIELDS
from benchmark.schema import SheetSchema, col_index_to_a1, next_id
from benchmark.sheets_client import SheetsAPI


@dataclass
class AccountResult:
    account_id: str
    is_new: bool


def find_or_create_account(
    api: SheetsAPI,
    config: Config,
    account_name: str,
    profile_url: str | None = None,
    followers: int | None = None,
) -> AccountResult:
    schema = SheetSchema.load(api, config.accounts_sheet_name)

    name_col = schema.require_column("account_name", ACCOUNTS_FIELDS["account_name"])
    id_col = schema.require_column("account_id", ACCOUNTS_FIELDS["account_id"])

    rows = schema.all_values()
    target = account_name.strip().lower()
    for row in rows:
        existing_name = row[name_col].strip().lower() if name_col < len(row) else ""
        if existing_name and existing_name == target:
            existing_id = row[id_col].strip() if id_col < len(row) else ""
            if existing_id:
                return AccountResult(account_id=existing_id, is_new=False)

    existing_ids = [row[id_col] for row in rows if id_col < len(row)]
    new_id = next_id(existing_ids, prefix="ACC")

    row_values: list[object] = [""] * len(schema.headers)
    row_values[id_col] = new_id
    row_values[name_col] = account_name

    profile_col = schema.find_column(ACCOUNTS_FIELDS["profile_url"])
    if profile_col is not None and profile_url:
        row_values[profile_col] = profile_url

    followers_col = schema.find_column(ACCOUNTS_FIELDS["followers"])
    if followers_col is not None and followers is not None:
        row_values[followers_col] = followers

    api.append_row(config.accounts_sheet_name, row_values)
    return AccountResult(account_id=new_id, is_new=True)


__all__ = ["AccountResult", "find_or_create_account", "col_index_to_a1"]
