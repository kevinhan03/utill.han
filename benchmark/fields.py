"""Logical field -> candidate Sheet header aliases.

The first alias that actually exists as a header in the live Sheet wins
(see schema.SheetSchema.find_column). Add more aliases here if the real
sheet uses wording we haven't seen yet — never hardcode a column letter.
"""

from __future__ import annotations

ACCOUNTS_FIELDS: dict[str, list[str]] = {
    "account_id": ["Account ID", "계정 ID"],
    "account_name": ["계정명", "계정 이름", "Account Name", "username", "아이디"],
    "profile_url": ["프로필 URL", "프로필 링크", "Profile URL", "URL"],
    "followers": ["팔로워 수", "팔로워"],
}

POSTS_IDENTITY_FIELDS: dict[str, list[str]] = {
    "post_id": ["Post ID", "게시물 ID"],
    "account_id": ["Account ID", "계정 ID"],
    "account_name": ["계정명", "계정 이름", "Account Name"],
    "post_url": ["게시물 URL", "URL", "Post URL"],
}

QUICK_CAPTURE_FIELDS: dict[str, list[str]] = {
    **POSTS_IDENTITY_FIELDS,
    "published_date": ["게시일"],
    "captured_date": ["수집일"],
    "format": ["포맷"],
    "slide_count": ["페이지/컷 수", "페이지/컷수", "컷수"],
    "topic": ["콘텐츠 주제"],
    "content_type": ["콘텐츠 유형"],
    "hook_type": ["훅 유형"],
    "thumbnail_copy": ["썸네일 문구"],
    "likes": ["좋아요"],
    "comments": ["댓글"],
    "views": ["조회"],
    "followers": ["팔로워 수"],
    "analysis_status": ["분석 상태"],
}

DEEP_ANALYZE_FIELDS: dict[str, list[str]] = {
    "post_url": POSTS_IDENTITY_FIELDS["post_url"],
    "copy_patterns": ["문구 패턴"],
    "hook_mechanism": ["후킹 포인트"],
    "structure_types": ["구조 유형"],
    "save_reasons": ["저장 이유"],
    "share_reasons": ["공유 이유"],
    "page_flow": ["페이지 구조 요약"],
    "why_it_worked": ["왜 잘됐는가"],
    "digmore_application": [
        "dig.more_ 적용 아이디어",
        "dig.more 적용 아이디어",
        "digmore_ 적용 아이디어",
    ],
    "analysis_status": ["분석 상태"],
}

MULTISELECT_QUICK_CAPTURE_FIELDS = {"format", "content_type", "hook_type"}
MULTISELECT_DEEP_ANALYZE_FIELDS = {"copy_patterns", "structure_types", "save_reasons", "share_reasons"}
