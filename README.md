# utill.han

Instagram fashion/media content benchmark automation for `dig.more_`.

**Flow:** open an Instagram post in Chrome → trigger Quick Capture or Deep
Analyze → Claude reads the open page → structured, validated data is
written into the existing **패션 매거진 콘텐츠 벤치마크** Google Sheet.
Google Sheets keeps handling the quantitative math (경과일, 좋아요율, 히트
등급, etc.) — this project never overwrites those formulas.

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your Google service-account credentials
```

See [`docs/SETUP.md`](docs/SETUP.md) for full setup (service account,
sharing the sheet, first-run verification) before using this for real.

## Usage

Normally triggered through the `quick-capture` / `deep-analyze` Claude
Skills (`.claude/skills/`) while an Instagram post is open — Claude
extracts the data and calls this CLI for you. It can also be called
directly:

```bash
python -m benchmark.cli quick-capture --json '{
  "account_name": "example_mag",
  "post_url": "https://www.instagram.com/p/XXXXXXXX/",
  "format": ["캐러셀"],
  "slide_count": 8,
  "topic": "보트슈즈 트렌드",
  "content_type": ["트렌드 설명", "제품 추천"],
  "hook_type": ["의외의 사실"],
  "thumbnail_copy": "요즘 다시 보이기 시작한 이 신발",
  "likes": 4200,
  "comments": 32,
  "followers": 82000
}'

python -m benchmark.cli deep-analyze --json '{
  "post_url": "https://www.instagram.com/p/XXXXXXXX/",
  "copy_patterns": ["정보 격차", "선언·단정"],
  "hook_mechanism": "아이템명을 바로 공개하지 않고 유행 현상만 제시해 정답 확인 욕구를 만든다.",
  "structure_types": ["트렌드-추천"],
  "save_reasons": ["구매 참고", "자료 보관"],
  "share_reasons": ["친구 취향"],
  "page_flow": "표지 → 유행 현상 → 배경 → 착용 사례 → 브랜드 사례 → 제품 추천",
  "why_it_worked": "① 현재성이 높은 아이템 ② 답을 숨긴 썸네일 ③ 구매 가능한 제품까지 연결",
  "digmore_application": "트렌드 콘텐츠에서 아이템명을 처음부터 노출하지 않고 현상을 먼저 보여준 뒤 제품군으로 확장한다."
}'
```

## What this does and doesn't do

- Deduplicates on the normalized Instagram URL — re-running Quick Capture
  or running Deep Analyze on an already-captured post updates the existing
  row, never creates a duplicate.
- Never fabricates hidden metrics (saves, shares, unclear dates) — those
  stay blank.
- Never writes to the sheet's calculated columns (경과일, 좋아요율, 저장률,
  공유률, 종합 반응률, 계정 평균 저장/공유 대비, 히트 배수, 히트 등급).
- Does not crawl accounts, auto-follow/like/comment, or bulk-scrape. One
  open post → one reliable structured capture, by design.

## Project layout

```
benchmark/            core package (no network calls outside sheets_client.py)
  config.py           env/secrets loading
  models.py           Quick Capture / Deep Analyze schema + enum validation
  fields.py           logical field -> Sheet header alias candidates
  schema.py           dynamic header discovery, ID gen, multi-select delimiter detection
  urls.py             Instagram URL normalization (dedup key)
  accounts.py         Accounts tab find-or-create
  posts.py            Posts tab dedup + Quick Capture / Deep Analyze writes
  sheets_client.py    Google Sheets API wrapper
  cli.py              CLI entry point used by the Skills
tests/                 unit tests against an in-memory fake Sheets API
.claude/skills/        quick-capture / deep-analyze Claude Skills
docs/SETUP.md          full setup + known limitations
```

## Tests

```bash
python3 -m unittest discover -s tests -t .
```
