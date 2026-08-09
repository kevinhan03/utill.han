import unittest

from benchmark.schema import (
    FORMULA_PROTECTED_HEADERS,
    SchemaError,
    SheetSchema,
    col_index_to_a1,
    detect_multiselect_delimiter,
    next_id,
)
from tests.fake_sheets import make_benchmark_sheets


class TestColIndexToA1(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(col_index_to_a1(0), "A")
        self.assertEqual(col_index_to_a1(25), "Z")
        self.assertEqual(col_index_to_a1(26), "AA")
        self.assertEqual(col_index_to_a1(27), "AB")


class TestNextId(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(next_id([], prefix="ACC"), "ACC-001")

    def test_increments_from_max(self):
        self.assertEqual(next_id(["ACC-001", "ACC-002", "ACC-007"], prefix="ACC"), "ACC-008")

    def test_ignores_other_prefixes_and_blanks(self):
        self.assertEqual(next_id(["POST-005", "", "ACC-003"], prefix="ACC"), "ACC-004")

    def test_does_not_reuse_gaps(self):
        # even if ACC-002 was deleted, next should be based on the max seen, not fill gaps
        self.assertEqual(next_id(["ACC-001", "ACC-005"], prefix="ACC"), "ACC-006")


class TestDetectMultiselectDelimiter(unittest.TestCase):
    def test_defaults_when_no_data(self):
        self.assertEqual(detect_multiselect_delimiter([]), ", ")
        self.assertEqual(detect_multiselect_delimiter(["", "  "]), ", ")

    def test_detects_slash(self):
        self.assertEqual(detect_multiselect_delimiter(["트렌드 설명 / 제품 추천", "스타일링"]), " / ")

    def test_detects_comma_space(self):
        self.assertEqual(detect_multiselect_delimiter(["트렌드 설명, 제품 추천"]), ", ")


class TestSheetSchema(unittest.TestCase):
    def setUp(self):
        self.api = make_benchmark_sheets()

    def test_loads_headers(self):
        schema = SheetSchema.load(self.api, "Posts")
        self.assertIn("게시물 URL", schema.headers)
        self.assertIn("Post ID", schema.header_index)

    def test_find_column_uses_alias_priority(self):
        schema = SheetSchema.load(self.api, "Posts")
        idx = schema.find_column(["Post URL", "게시물 URL"])
        self.assertEqual(schema.headers[idx], "게시물 URL")

    def test_require_column_missing_raises(self):
        schema = SheetSchema.load(self.api, "Posts")
        with self.assertRaises(SchemaError):
            schema.require_column("nonexistent", ["이런 컬럼 없음"])

    def test_formula_columns_are_protected(self):
        schema = SheetSchema.load(self.api, "Posts")
        for header in FORMULA_PROTECTED_HEADERS:
            with self.assertRaises(SchemaError):
                schema.require_column(header, [header])


if __name__ == "__main__":
    unittest.main()
