---
name: quick-capture
description: Capture the currently-open Instagram post into the 패션 매거진 콘텐츠 벤치마크 Google Sheet with minimal friction. Use when the user has an Instagram post open in Chrome and asks to capture/save/log it, or invokes /quick-capture.
---

# Quick Capture

Goal: collect the currently open Instagram post into the Posts tab with
near-zero manual entry. Speed over depth — this is not Deep Analyze.

## 1. Read the open Instagram post

Use whatever browser-inspection tool is connected (Chrome extension,
DevTools MCP, Playwright MCP, etc.) to read the **currently active tab**.
If none is connected, tell the user you can't read the page and ask them
to paste the post URL plus any visible caption/counts instead — do not
guess.

Extract only what's actually visible:
- canonical post URL
- username
- visible date (if Instagram shows one — hovering/exact text only, don't infer)
- caption text
- visible like / comment / view counts
- carousel slide count (dots/counter), if it's a carousel
- thumbnail/overlay text on the first visible slide, verbatim
- follower count, if visible on the profile

**Never fabricate a value.** Hidden likes, hidden shares/saves, unclear
dates, uncertain page counts, unreadable thumbnail text → leave that field
out of the JSON entirely (not `null`-as-a-guess, just omit it).

## 2. Classify

- **포맷** (pick from: 캐러셀, 릴스, 단일 이미지) — from what's visible, not assumed.
- **콘텐츠 유형** (multiple allowed: 브랜드 소개, 트렌드 설명, 제품 추천, 패션 역사, 스타일링, 인터뷰, 뉴스·이슈, 리스트형)
- **훅 유형** (multiple allowed: 질문형, 숫자형, 유명인 활용, 의외의 사실, 문제 제기, 강한 비주얼, 직접적 효익)
- **콘텐츠 주제**: a short factual description, e.g. "발레 플랫 재유행" — never a vague label like "좋은 게시물".
- **썸네일 문구**: preserve visible wording exactly — don't paraphrase, don't drop numbers/names/punctuation. Multiple lines: join with spaces or `/`. No meaningful text → omit.

## 3. Build the JSON and call the CLI

```json
{
  "account_name": "...",
  "post_url": "...",
  "published_date": "YYYY-MM-DD or omit",
  "captured_date": "today's date, YYYY-MM-DD",
  "format": ["캐러셀"],
  "slide_count": 8,
  "topic": "...",
  "content_type": ["트렌드 설명"],
  "hook_type": ["의외의 사실"],
  "thumbnail_copy": "...",
  "likes": 4200,
  "comments": 32,
  "views": null,
  "followers": 82000
}
```

Omit any key you don't have a reliable value for — don't include it as
`null` unless it's genuinely a numeric field you're choosing to leave
unset. Then run (from the repo root, with `.env` configured per
`docs/SETUP.md`):

```bash
python -m benchmark.cli quick-capture --json '<the JSON above>'
```

The CLI handles: URL normalization, dedup against existing Posts rows,
Account ID/Post ID generation or reuse, and setting 분석 상태 to `1차 분석`
(or `미분석` if too little could be classified). It never touches formula
columns (경과일, 좋아요율, 히트 등급, etc.).

## 4. Report back

If the command succeeds, it prints a confirmation line — relay it as-is,
e.g.:

```
저장 완료 — @example_mag / 캐러셀 / "요즘 다시 보이기 시작한 이 신발" / 좋아요 4,200
```

If it fails, the CLI's stderr says exactly what went wrong (missing
column, invalid enum value, missing credentials, etc.) and exits non-zero.
Report the real error to the user — don't claim success, and don't retry
silently with fabricated data. Offer to fix and re-run.

Do not expose the raw JSON to the user unless they're debugging.
