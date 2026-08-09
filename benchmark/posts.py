"""Posts tab: dedup by URL, Quick Capture append/update, Deep Analyze update."""

from __future__ import annotations

from dataclasses import dataclass

from benchmark.accounts import find_or_create_account
from benchmark.config import Config
from benchmark.fields import (
    DEEP_ANALYZE_FIELDS,
    MULTISELECT_DEEP_ANALYZE_FIELDS,
    MULTISELECT_QUICK_CAPTURE_FIELDS,
    POSTS_IDENTITY_FIELDS,
    QUICK_CAPTURE_FIELDS,
)
from benchmark.models import DeepAnalyzeData, QuickCaptureData
from benchmark.schema import SheetSchema, col_index_to_a1, detect_multiselect_delimiter, join_multiselect, next_id
from benchmark.sheets_client import SheetsAPI
from benchmark.urls import normalize_instagram_url


class PostNotFoundError(RuntimeError):
    """Raised by Deep Analyze when no Quick Capture row exists yet."""


@dataclass
class WriteResult:
    post_id: str
    account_id: str
    row_number: int  # 1-based sheet row
    is_new_row: bool


def _find_row_by_url(schema: SheetSchema, url_col: int, normalized_url: str) -> tuple[int, list[str]] | None:
    """Returns (1-based row number, row values) or None."""
    rows = schema.all_values()
    for i, row in enumerate(rows):
        cell = row[url_col] if url_col < len(row) else ""
        if cell and normalize_instagram_url(cell) == normalized_url:
            return i + 2, row  # +2: header row + 1-based index
    return None


def _cell_value(multiselect_fields: set[str], schema: SheetSchema, field_name: str, col: int, value) -> object:
    if field_name in multiselect_fields and isinstance(value, list):
        existing_sample = schema.column_values(col)
        delimiter = detect_multiselect_delimiter(existing_sample)
        return join_multiselect(value, delimiter)
    if value is None:
        return ""
    return value


def quick_capture(api: SheetsAPI, config: Config, data: QuickCaptureData) -> WriteResult:
    data.validate()
    normalized_url = normalize_instagram_url(data.post_url)
    data.post_url = normalized_url
    resolved_status = data.resolve_status()

    schema = SheetSchema.load(api, config.posts_sheet_name)
    url_col = schema.require_column("post_url", POSTS_IDENTITY_FIELDS["post_url"])

    existing = _find_row_by_url(schema, url_col, normalized_url)

    account = find_or_create_account(api, config, data.account_name, followers=data.followers)

    values: dict[str, object] = {
        "account_id": account.account_id,
        "account_name": data.account_name,
        "post_url": normalized_url,
        "published_date": data.published_date,
        "captured_date": data.captured_date,
        "format": data.format,
        "slide_count": data.slide_count,
        "topic": data.topic,
        "content_type": data.content_type,
        "hook_type": data.hook_type,
        "thumbnail_copy": data.thumbnail_copy,
        "likes": data.likes,
        "comments": data.comments,
        "views": data.views,
        "followers": data.followers,
        "analysis_status": resolved_status,
    }
    # Drop fields Claude didn't actually observe so we don't blank out
    # a value a previous capture already recorded.
    values = {k: v for k, v in values.items() if v not in (None, [], "")}

    if existing is not None:
        row_number, _row_values = existing
        for field_name, value in values.items():
            if field_name in ("account_id", "account_name", "post_url"):
                continue  # identity fields: don't rewrite on re-capture
            col = schema.find_column(QUICK_CAPTURE_FIELDS[field_name])
            if col is None:
                continue
            cell = _cell_value(MULTISELECT_QUICK_CAPTURE_FIELDS, schema, field_name, col, value)
            a1 = f"'{config.posts_sheet_name}'!{col_index_to_a1(col)}{row_number}"
            api.update_values(a1, [[cell]])
        post_id_col = schema.find_column(POSTS_IDENTITY_FIELDS["post_id"])
        existing_post_id = _row_values[post_id_col] if post_id_col is not None and post_id_col < len(_row_values) else ""
        return WriteResult(post_id=existing_post_id, account_id=account.account_id, row_number=row_number, is_new_row=False)

    # New row.
    post_id_col = schema.require_column("post_id", POSTS_IDENTITY_FIELDS["post_id"])
    all_ids = [row[post_id_col] for row in schema.all_values() if post_id_col < len(row)]
    new_post_id = next_id(all_ids, prefix="POST")

    values["post_id"] = new_post_id

    row_values: list[object] = [""] * len(schema.headers)
    for field_name, value in values.items():
        col = schema.find_column(QUICK_CAPTURE_FIELDS[field_name])
        if col is None:
            continue
        row_values[col] = _cell_value(MULTISELECT_QUICK_CAPTURE_FIELDS, schema, field_name, col, value)

    api.append_row(config.posts_sheet_name, row_values)
    return WriteResult(post_id=new_post_id, account_id=account.account_id, row_number=-1, is_new_row=True)


def deep_analyze(api: SheetsAPI, config: Config, data: DeepAnalyzeData) -> WriteResult:
    data.validate()
    normalized_url = normalize_instagram_url(data.post_url)

    schema = SheetSchema.load(api, config.posts_sheet_name)
    url_col = schema.require_column("post_url", POSTS_IDENTITY_FIELDS["post_url"])

    existing = _find_row_by_url(schema, url_col, normalized_url)
    if existing is None:
        raise PostNotFoundError(
            f"No Posts row found for {normalized_url}. Run Quick Capture first, "
            "then Deep Analyze."
        )
    row_number, row_values = existing

    values: dict[str, object] = {
        "copy_patterns": data.copy_patterns,
        "hook_mechanism": data.hook_mechanism,
        "structure_types": data.structure_types,
        "save_reasons": data.save_reasons,
        "share_reasons": data.share_reasons,
        "page_flow": data.page_flow,
        "why_it_worked": data.why_it_worked,
        "digmore_application": data.digmore_application,
        "analysis_status": data.analysis_status,
    }
    values = {k: v for k, v in values.items() if v not in (None, [], "")}

    for field_name, value in values.items():
        col = schema.find_column(DEEP_ANALYZE_FIELDS[field_name])
        if col is None:
            continue
        cell = _cell_value(MULTISELECT_DEEP_ANALYZE_FIELDS, schema, field_name, col, value)
        a1 = f"'{config.posts_sheet_name}'!{col_index_to_a1(col)}{row_number}"
        api.update_values(a1, [[cell]])

    post_id_col = schema.find_column(POSTS_IDENTITY_FIELDS["post_id"])
    account_id_col = schema.find_column(POSTS_IDENTITY_FIELDS["account_id"])
    post_id = row_values[post_id_col] if post_id_col is not None and post_id_col < len(row_values) else ""
    account_id = row_values[account_id_col] if account_id_col is not None and account_id_col < len(row_values) else ""

    return WriteResult(post_id=post_id, account_id=account_id, row_number=row_number, is_new_row=False)
