# Setup

This project writes structured data Claude extracts from an open Instagram
post into the existing **패션 매거진 콘텐츠 벤치마크** Google Sheet
(`1fqdp2v1ljgNx-p95hCdt4qRxcaxaLa-XjGqp-TD3nDQ`). It does not create a new
spreadsheet.

## 1. Google Cloud service account

1. In a Google Cloud project, enable the **Google Sheets API**.
2. Create a service account and download its JSON key.
3. Open the spreadsheet and **share it with the service account's
   `client_email`** (found in the JSON key) with **Editor** access. Without
   this share, every write will fail with a permissions error.

## 2. Local environment

```bash
pip install -r requirements.txt
cp .env.example .env
# edit .env: set GOOGLE_APPLICATION_CREDENTIALS to the key file path
```

`BENCHMARK_SPREADSHEET_ID` is already pre-filled to the existing sheet in
`.env.example` — leave it as-is unless you're deliberately pointing at a
test copy.

## 3. Chrome-side integration

This project does not ship a browser extension. It assumes Claude already
has some way to read the DOM of the Instagram tab you have open locally —
e.g. the Claude in Chrome extension, a Chrome DevTools MCP connector, or a
Playwright MCP connector. Whichever one you have connected, the
`quick-capture` / `deep-analyze` Skills in `.claude/skills/` use it to read
the page, then shell out to this project's CLI to write the Sheet.

If no browser-inspection tool is connected, Claude cannot read the page and
will ask you to paste the relevant visible text/counts instead.

## 4. First run — verify before trusting it

The Sheets integration **reads the real header row at run time** rather
than hardcoding column letters — nobody building this had live access to
confirm the exact header text, so field resolution is alias-based (see
`benchmark/fields.py`). Before running Quick Capture on real data:

```bash
python -m benchmark.cli quick-capture --debug --json '{
  "account_name": "test_account",
  "post_url": "https://www.instagram.com/p/TEST/",
  "format": ["단일 이미지"],
  "topic": "설정 테스트"
}'
```

Then open the Sheet and confirm:
- the row landed in the right columns
- no formula columns (경과일, 좋아요율, 히트 등급, …) were touched
- the `Posts`/`Accounts` tab names match `BENCHMARK_POSTS_SHEET` /
  `BENCHMARK_ACCOUNTS_SHEET` (defaults: `Posts`, `Accounts`)

Delete the test row afterward.

If a required column can't be found, the CLI fails loudly with the exact
header names it tried and the actual headers it saw — add the real header
text as an alias in `benchmark/fields.py` and retry. It never guesses a
column.

## 5. Multi-select cell format

Fields like 콘텐츠 유형, 훅 유형, 문구 패턴, etc. can hold multiple values.
On every write, the code samples existing non-empty cells in that column
and infers the delimiter already in use (comma, `/`, etc.). If the column
has no existing data to infer from, it defaults to `", "`. If your sheet
uses native multi-select "chips" (Google Sheets dropdown chips), the API
can only write a delimited string into the cell — it cannot programmatically
create chip objects. Written values still populate the cell and should
render as chips if the column's data validation is already configured for
that dropdown list; this is the least-destructive approach available via
the Sheets API.

## Known limitations

- Column headers, exact enum wording, and multi-select delimiter were not
  verified against the live sheet before this was built — the schema
  module is defensive (see above) but a first real-data test pass is
  required.
- Reel spoken/audio content is never transcribed — only visible
  overlay text, caption, and observable structure.
- Hidden metrics (saves, shares, private accounts' follower counts, etc.)
  are always left blank, never estimated.
- Deep Analyze requires a Quick Capture row to already exist for that URL
  (by design — see the project spec's Duplicate Handling section).
