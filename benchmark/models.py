"""Structured intermediate schema for Quick Capture / Deep Analyze.

These mirror the JSON shapes Claude is expected to produce after
inspecting the open Instagram page. Nothing here talks to the network —
this module only normalizes and validates the data Claude already
observed, before it's handed to the Sheets writer.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Allowed value sets (see the project spec — these correspond to the
# Sheet's dropdown / multi-select validation lists).
# ---------------------------------------------------------------------------

FORMAT_VALUES = {"캐러셀", "릴스", "단일 이미지"}

CONTENT_TYPE_VALUES = {
    "브랜드 소개",
    "트렌드 설명",
    "제품 추천",
    "패션 역사",
    "스타일링",
    "인터뷰",
    "뉴스·이슈",
    "리스트형",
}

HOOK_TYPE_VALUES = {
    "질문형",
    "숫자형",
    "유명인 활용",
    "의외의 사실",
    "문제 제기",
    "강한 비주얼",
    "직접적 효익",
}

COPY_PATTERN_VALUES = {
    "질문형",
    "반전·의외성",
    "정보 격차",
    "숫자·리스트",
    "문제 제기",
    "직접적 효익",
    "대조·비교",
    "유명인·브랜드 선두",
    "선언·단정",
}

STRUCTURE_TYPE_VALUES = {
    "스토리텔링",
    "리스트",
    "비교",
    "문제-해결",
    "역사-현재",
    "인물-아이템",
    "트렌드-추천",
}

SAVE_REASON_VALUES = {
    "구매 참고",
    "브랜드 기억",
    "스타일링 참고",
    "정보 압축",
    "나중에 읽기",
    "자료 보관",
}

SHARE_REASON_VALUES = {
    "친구 취향",
    "화제성",
    "의견 교환",
    "정체성 표현",
    "놀라운 정보",
    "커뮤니티 적합",
}

QUICK_CAPTURE_STATUS_VALUES = {"1차 분석", "미분석"}
DEEP_ANALYZE_STATUS_VALUE = "상세 분석"


class ValidationError(ValueError):
    """Raised when Claude-supplied data doesn't match the sheet's allowed values."""


def _validate_multiselect(field_name: str, values: list[str], allowed: set[str]) -> list[str]:
    if not values:
        return []
    bad = [v for v in values if v not in allowed]
    if bad:
        raise ValidationError(
            f"{field_name}: invalid value(s) {bad!r}. Allowed: {sorted(allowed)}"
        )
    # de-dupe while preserving order
    seen: list[str] = []
    for v in values:
        if v not in seen:
            seen.append(v)
    return seen


def _validate_single(field_name: str, value: str | None, allowed: set[str]) -> str | None:
    if value is None:
        return None
    if value not in allowed:
        raise ValidationError(f"{field_name}: invalid value {value!r}. Allowed: {sorted(allowed)}")
    return value


@dataclass
class QuickCaptureData:
    account_name: str
    post_url: str

    published_date: str | None = None
    captured_date: str | None = None

    format: list[str] = field(default_factory=list)
    slide_count: int | None = None
    topic: str | None = None
    content_type: list[str] = field(default_factory=list)
    hook_type: list[str] = field(default_factory=list)
    thumbnail_copy: str | None = None

    likes: int | None = None
    comments: int | None = None
    views: int | None = None
    followers: int | None = None

    analysis_status: str | None = None  # computed if omitted; see resolve_status()

    def validate(self) -> None:
        if not self.account_name.strip():
            raise ValidationError("account_name is required")
        if not self.post_url.strip():
            raise ValidationError("post_url is required")
        self.format = _validate_multiselect("format", self.format, FORMAT_VALUES)
        self.content_type = _validate_multiselect("content_type", self.content_type, CONTENT_TYPE_VALUES)
        self.hook_type = _validate_multiselect("hook_type", self.hook_type, HOOK_TYPE_VALUES)
        if self.analysis_status is not None:
            _validate_single("analysis_status", self.analysis_status, QUICK_CAPTURE_STATUS_VALUES)

    def resolve_status(self) -> str:
        """Compute 분석 상태 if Claude didn't already set it.

        '너무 불완전' == no format AND no topic AND no content_type/hook_type
        classification could be made at all.
        """
        if self.analysis_status:
            return self.analysis_status
        has_classification = bool(self.topic) or bool(self.content_type) or bool(self.hook_type)
        has_format = bool(self.format)
        if has_format and has_classification:
            return "1차 분석"
        return "미분석"


@dataclass
class DeepAnalyzeData:
    post_url: str

    copy_patterns: list[str] = field(default_factory=list)
    hook_mechanism: str | None = None
    structure_types: list[str] = field(default_factory=list)
    save_reasons: list[str] = field(default_factory=list)
    share_reasons: list[str] = field(default_factory=list)
    page_flow: str | None = None
    why_it_worked: str | None = None
    digmore_application: str | None = None

    analysis_status: str = DEEP_ANALYZE_STATUS_VALUE

    def validate(self) -> None:
        if not self.post_url.strip():
            raise ValidationError("post_url is required to locate the existing row")
        self.copy_patterns = _validate_multiselect("copy_patterns", self.copy_patterns, COPY_PATTERN_VALUES)
        self.structure_types = _validate_multiselect(
            "structure_types", self.structure_types, STRUCTURE_TYPE_VALUES
        )
        self.save_reasons = _validate_multiselect("save_reasons", self.save_reasons, SAVE_REASON_VALUES)
        self.share_reasons = _validate_multiselect("share_reasons", self.share_reasons, SHARE_REASON_VALUES)
        if self.analysis_status != DEEP_ANALYZE_STATUS_VALUE:
            raise ValidationError(
                f"analysis_status for Deep Analyze must be {DEEP_ANALYZE_STATUS_VALUE!r}"
            )
