"""CLI entry point used by the Quick Capture / Deep Analyze Claude Skills.

Usage:
    python -m benchmark.cli quick-capture --json '{...}'
    python -m benchmark.cli quick-capture --json-file capture.json
    python -m benchmark.cli deep-analyze --json '{...}'

Reads structured JSON Claude already extracted from the open Instagram
page (see docs/SETUP.md for the exact shape) and writes it into the
existing benchmark Sheet. Never fabricates data — it only writes what's
in the JSON.
"""

from __future__ import annotations

import argparse
import json
import sys

from benchmark.config import ConfigError, load_config
from benchmark.models import DeepAnalyzeData, QuickCaptureData, ValidationError
from benchmark.posts import PostNotFoundError, WriteResult, deep_analyze, quick_capture
from benchmark.schema import SchemaError
from benchmark.sheets_client import build_sheets_api


def _read_json(args: argparse.Namespace) -> dict:
    if args.json_file:
        with open(args.json_file, encoding="utf-8") as f:
            return json.load(f)
    if args.json:
        return json.loads(args.json)
    raw = sys.stdin.read()
    if not raw.strip():
        raise SystemExit("No JSON provided (use --json, --json-file, or pipe to stdin).")
    return json.loads(raw)


def _quick_capture_confirmation(data: QuickCaptureData, result: WriteResult) -> str:
    parts = [f"@{data.account_name}"]
    if data.format:
        parts.append("/".join(data.format))
    if data.thumbnail_copy:
        snippet = data.thumbnail_copy if len(data.thumbnail_copy) <= 30 else data.thumbnail_copy[:30] + "…"
        parts.append(f'"{snippet}"')
    if data.likes is not None:
        parts.append(f"좋아요 {data.likes:,}")
    return "저장 완료 — " + " / ".join(parts)


def _deep_analyze_confirmation(data: DeepAnalyzeData) -> str:
    parts = []
    if data.copy_patterns:
        parts.append(" + ".join(data.copy_patterns))
    if data.structure_types:
        parts.append("·".join(data.structure_types) + " 구조")
    if data.digmore_application:
        parts.append("적용 아이디어 저장")
    return "상세 분석 완료 — " + " / ".join(parts)


def cmd_quick_capture(args: argparse.Namespace) -> int:
    payload = _read_json(args)
    try:
        data = QuickCaptureData(**payload)
    except TypeError as e:
        print(f"저장 실패: JSON 필드 오류 — {e}", file=sys.stderr)
        return 1
    try:
        config = load_config()
        api = build_sheets_api(config)
        result = quick_capture(api, config, data)
    except (ConfigError, ValidationError, SchemaError) as e:
        print(f"저장 실패: {e}", file=sys.stderr)
        print("구조화된 데이터는 보존되어 있으니, 문제 해결 후 동일한 JSON으로 재시도하세요.", file=sys.stderr)
        if args.debug:
            print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    print(_quick_capture_confirmation(data, result))
    if args.debug:
        print(json.dumps({"post_id": result.post_id, "account_id": result.account_id, "is_new_row": result.is_new_row}, ensure_ascii=False))
    return 0


def cmd_deep_analyze(args: argparse.Namespace) -> int:
    payload = _read_json(args)
    try:
        data = DeepAnalyzeData(**payload)
    except TypeError as e:
        print(f"분석 실패: JSON 필드 오류 — {e}", file=sys.stderr)
        return 1
    try:
        config = load_config()
        api = build_sheets_api(config)
        deep_analyze(api, config, data)
    except PostNotFoundError as e:
        print(f"분석 실패: {e}", file=sys.stderr)
        return 2
    except (ConfigError, ValidationError, SchemaError) as e:
        print(f"분석 실패: {e}", file=sys.stderr)
        if args.debug:
            print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    print(_deep_analyze_confirmation(data))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="benchmark", description="Instagram fashion benchmark capture CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    for name, handler in (("quick-capture", cmd_quick_capture), ("deep-analyze", cmd_deep_analyze)):
        p = sub.add_parser(name)
        group = p.add_mutually_exclusive_group()
        group.add_argument("--json", help="Inline JSON payload")
        group.add_argument("--json-file", help="Path to a JSON file")
        p.add_argument("--debug", action="store_true", help="Print raw structured data too")
        p.set_defaults(func=handler)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
