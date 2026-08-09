"""In-memory fake of the SheetsAPI protocol, for tests without network access."""

from __future__ import annotations

import re

from benchmark.schema import col_index_to_a1


def _col_letters_to_index(letters: str) -> int:
    index = 0
    for ch in letters:
        index = index * 26 + (ord(ch) - ord("A") + 1)
    return index - 1


class FakeSheetsAPI:
    def __init__(self, sheets: dict[str, list[list[str]]]):
        # sheets: sheet_name -> rows (row 0 = header)
        self.sheets = {name: [list(row) for row in rows] for name, rows in sheets.items()}

    def _sheet_name_from_range(self, a1_range: str) -> str:
        m = re.match(r"^'([^']+)'!", a1_range)
        assert m, f"unsupported range: {a1_range}"
        return m.group(1)

    def get_values(self, a1_range: str) -> list[list[str]]:
        sheet_name = self._sheet_name_from_range(a1_range)
        rest = a1_range.split("!", 1)[1]
        rows = self.sheets.get(sheet_name, [])

        if re.match(r"^\d+:\d+$", rest):
            start, end = (int(x) for x in rest.split(":"))
            return [list(r) for r in rows[start - 1 : end]]

        m = re.match(r"^([A-Z]+)(\d+):([A-Z]+)$", rest)
        if m:
            start_row = int(m.group(2))
            return [list(r) for r in rows[start_row - 1 :]]

        raise AssertionError(f"unsupported range: {a1_range}")

    def update_values(self, a1_range: str, values: list[list[object]]) -> None:
        sheet_name = self._sheet_name_from_range(a1_range)
        rest = a1_range.split("!", 1)[1]
        m = re.match(r"^([A-Z]+)(\d+)$", rest)
        assert m, f"update_values only supports single-cell ranges in the fake, got {a1_range}"
        col = _col_letters_to_index(m.group(1))
        row = int(m.group(2))

        rows = self.sheets.setdefault(sheet_name, [])
        while len(rows) < row:
            rows.append([])
        while len(rows[row - 1]) <= col:
            rows[row - 1].append("")
        rows[row - 1][col] = values[0][0]

    def append_row(self, sheet_name: str, values: list[object]) -> None:
        rows = self.sheets.setdefault(sheet_name, [])
        rows.append(list(values))


def make_benchmark_sheets() -> FakeSheetsAPI:
    accounts_header = ["Account ID", "계정명", "프로필 URL", "팔로워 수"]
    posts_header = [
        "Post ID",
        "Account ID",
        "계정명",
        "게시물 URL",
        "게시일",
        "수집일",
        "포맷",
        "페이지/컷 수",
        "콘텐츠 주제",
        "콘텐츠 유형",
        "훅 유형",
        "썸네일 문구",
        "좋아요",
        "댓글",
        "조회",
        "팔로워 수",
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
        "문구 패턴",
        "후킹 포인트",
        "구조 유형",
        "저장 이유",
        "공유 이유",
        "페이지 구조 요약",
        "왜 잘됐는가",
        "dig.more_ 적용 아이디어",
        "분석 상태",
    ]
    return FakeSheetsAPI({"Accounts": [accounts_header], "Posts": [posts_header]})
