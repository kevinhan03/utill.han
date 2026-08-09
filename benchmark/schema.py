"""Dynamic Sheet schema discovery.

We never hardcode column letters. Instead we read the real header row of
the live Sheet at run time and resolve each logical field to whatever
column actually has a matching header. This is deliberate: nobody in
this build had live access to the real spreadsheet to confirm exact
header text, so the safe approach is "ask the sheet", not "guess and
hardcode".
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from benchmark.sheets_client import SheetsAPI

# Columns whose formulas Quick Capture / Deep Analyze must NEVER write to.
# Kept here (not just "omitted from the field registries") so there's an
# explicit, checkable list guarding against accidental alias collisions.
FORMULA_PROTECTED_HEADERS = {
    "경과일",
    "좋아요율",
    "댓글률",
    "저장률",
    "공유률",
    "종합 반응률",
    "계정 평균 저장 대비",
    "계정 평균 공유 대비",
    "히트 배수",
    "히트 등급",
}


class SchemaError(RuntimeError):
    pass


def col_index_to_a1(index0: int) -> str:
    """0-based column index -> A1 column letters (0 -> A, 26 -> AA)."""
    index0 += 1
    letters = ""
    while index0 > 0:
        index0, rem = divmod(index0 - 1, 26)
        letters = chr(ord("A") + rem) + letters
    return letters


@dataclass
class SheetSchema:
    api: SheetsAPI
    sheet_name: str
    headers: list[str]
    header_index: dict[str, int]  # header text -> 0-based column index

    @classmethod
    def load(cls, api: SheetsAPI, sheet_name: str) -> "SheetSchema":
        rows = api.get_values(f"'{sheet_name}'!1:1")
        headers = [h.strip() for h in (rows[0] if rows else [])]
        header_index = {h: i for i, h in enumerate(headers) if h}
        return cls(api=api, sheet_name=sheet_name, headers=headers, header_index=header_index)

    def find_column(self, aliases: list[str]) -> int | None:
        for alias in aliases:
            if alias in self.header_index:
                return self.header_index[alias]
        return None

    def require_column(self, field_label: str, aliases: list[str]) -> int:
        idx = self.find_column(aliases)
        if idx is None:
            raise SchemaError(
                f"Could not find a column for '{field_label}' in sheet "
                f"'{self.sheet_name}'. Tried header names: {aliases}. "
                f"Actual headers found: {self.headers}"
            )
        header_text = self.headers[idx]
        if header_text in FORMULA_PROTECTED_HEADERS:
            raise SchemaError(
                f"Refusing to write to '{header_text}' — it's a formula "
                "column that Quick Capture/Deep Analyze must never overwrite."
            )
        return idx

    def all_values(self, min_rows: int = 2) -> list[list[str]]:
        """All data rows (excluding header), 0-indexed relative to row 2."""
        last_col = col_index_to_a1(len(self.headers) - 1) if self.headers else "Z"
        rows = self.api.get_values(f"'{self.sheet_name}'!A2:{last_col}")
        return rows

    def column_values(self, col_index: int) -> list[str]:
        rows = self.all_values()
        out = []
        for row in rows:
            out.append(row[col_index] if col_index < len(row) else "")
        return out


def next_id(existing_ids: list[str], prefix: str) -> str:
    """Generate the next sequential ID (e.g. ACC-004) from existing IDs.

    Inspects the max numeric suffix among IDs matching `prefix-<digits>`
    and increments by 1, zero-padded to at least 3 digits. Never reuses
    a deleted/skipped number — it only ever looks at the current max.
    """
    pattern = re.compile(rf"^{re.escape(prefix)}-(\d+)$")
    max_n = 0
    for existing in existing_ids:
        m = pattern.match(existing.strip())
        if m:
            max_n = max(max_n, int(m.group(1)))
    return f"{prefix}-{str(max_n + 1).zfill(3)}"


_DELIMITER_CANDIDATES = [", ", " / ", "/", ","]


def detect_multiselect_delimiter(existing_cell_values: list[str]) -> str:
    """Infer how the sheet already joins multi-select values in a cell.

    Falls back to ', ' (documented in docs/SETUP.md) when there isn't
    enough existing data to infer from — we deliberately don't invent a
    delimiter beyond that documented default.
    """
    scores = {d: 0 for d in _DELIMITER_CANDIDATES}
    for value in existing_cell_values:
        if not value or not value.strip():
            continue
        for d in _DELIMITER_CANDIDATES:
            if d in value:
                scores[d] += 1
                break  # count each cell once, for its best/first matching delimiter
    best = max(scores, key=lambda d: scores[d])
    if scores[best] == 0:
        return ", "
    return best


def join_multiselect(values: list[str], delimiter: str) -> str:
    return delimiter.join(values)
