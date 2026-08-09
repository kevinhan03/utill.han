---
name: deep-analyze
description: Produce a qualitative, evidence-based analysis of an Instagram post (page flow, hook mechanism, why it worked, dig.more_ adaptation) and update its existing row in the 패션 매거진 콘텐츠 벤치마크 Sheet. Use when the user asks to deep-analyze / analyze in depth a post, or invokes /deep-analyze.
---

# Deep Analyze

Goal: analyze one high-value (or manually flagged) post in depth and
update its Posts row. This is for posts worth studying, not every post —
see "When to run" below.

## 0. When to run

Recommended: hit multiple ≥ 1.5, or account's recent top 20-30%, or the
user manually asks for it regardless of performance (strategic interest
is always a valid reason). Don't auto-run this on everything.

## 1. Confirm the post is already captured

Deep Analyze updates an existing Posts row found by URL — it does not
create one. If the user hasn't run Quick Capture on this post yet, run
[quick-capture](../quick-capture/SKILL.md) first, then come back here.

## 2. Inspect thoroughly

- **Carousel**: go through every accessible slide, in order. Don't assume
  slide 1 represents the whole post — record the actual information flow.
- **Reel**: capture visible overlay text, caption, and observable
  structure. Never claim to transcribe spoken audio unless an actual
  transcript/captions are accessible to you.
- Keep observed vs. inferred separate internally. Don't fabricate
  anything not reliably visible.

## 3. Classify and write qualitative fields

- **문구 패턴** (multiple allowed): 질문형, 반전·의외성, 정보 격차, 숫자·리스트, 문제 제기, 직접적 효익, 대조·비교, 유명인·브랜드 선두, 선언·단정
- **후킹 포인트**: explain the *mechanism*, 1-2 sentences. Not "제목이 흥미롭다" — explain *why* it creates pull, e.g. "익숙한 신발에 예상 밖의 기원을 붙여 정답을 확인하기 위해 다음 장을 넘기게 만든다."
- **구조 유형** (multiple allowed): 스토리텔링, 리스트, 비교, 문제-해결, 역사-현재, 인물-아이템, 트렌드-추천 — classify editorial flow, not topic.
- **페이지 구조 요약**: describe the FUNCTION of each section/page, not a summary of the text. E.g. `질문형 표지 → 유행 현상 제시 → 역사적 배경 → 셀럽 사례 → 브랜드 사례 → 제품 추천 → CTA`. Keep compact; numbered form is fine.
- **저장 이유** (multiple allowed): 구매 참고, 브랜드 기억, 스타일링 참고, 정보 압축, 나중에 읽기, 자료 보관 — why would someone revisit this?
- **공유 이유** (multiple allowed): 친구 취향, 화제성, 의견 교환, 정체성 표현, 놀라운 정보, 커뮤니티 적합 — why would someone send this to a friend?
- **왜 잘됐는가**: at most 3 causes, structured `① ... ② ... ③ ...`. No generic praise, no false certainty about causality.
- **dig.more_ 적용 아이디어**: one transferable *principle*, not "copy this post." One idea unless two are genuinely necessary.

## 4. Build the JSON and call the CLI

```json
{
  "post_url": "https://www.instagram.com/p/XXXXXXXX/",
  "copy_patterns": ["정보 격차", "선언·단정"],
  "hook_mechanism": "...",
  "structure_types": ["트렌드-추천"],
  "save_reasons": ["구매 참고", "자료 보관"],
  "share_reasons": ["친구 취향"],
  "page_flow": "...",
  "why_it_worked": "① ... ② ... ③ ...",
  "digmore_application": "..."
}
```

```bash
python -m benchmark.cli deep-analyze --json '<the JSON above>'
```

The CLI finds the row by normalized URL, only overwrites the Deep Analyze
fields listed above (never factual Quick Capture fields, unless you
explicitly re-run quick-capture because deeper inspection corrected an
extraction error), and sets 분석 상태 to `상세 분석`.

If the CLI reports no matching row, run Quick Capture first — don't
retry Deep Analyze with fabricated identity fields.

## 5. Report back

Relay the CLI's confirmation line as-is, e.g.:

```
상세 분석 완료 — 정보 격차 + 반전·의외성 / 트렌드-추천 구조 / 적용 아이디어 저장
```

On failure, relay the actual error and don't claim success.
