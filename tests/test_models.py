import unittest

from benchmark.models import DeepAnalyzeData, QuickCaptureData, ValidationError


class TestQuickCaptureData(unittest.TestCase):
    def test_valid_passes(self):
        d = QuickCaptureData(
            account_name="example_mag",
            post_url="https://www.instagram.com/p/XXXXXXXX/",
            format=["캐러셀"],
            content_type=["트렌드 설명", "제품 추천"],
            hook_type=["의외의 사실"],
        )
        d.validate()  # should not raise

    def test_rejects_unknown_format(self):
        d = QuickCaptureData(account_name="a", post_url="u", format=["존재하지않는포맷"])
        with self.assertRaises(ValidationError):
            d.validate()

    def test_requires_account_name_and_url(self):
        with self.assertRaises(ValidationError):
            QuickCaptureData(account_name="", post_url="u").validate()
        with self.assertRaises(ValidationError):
            QuickCaptureData(account_name="a", post_url="").validate()

    def test_resolve_status_complete(self):
        d = QuickCaptureData(account_name="a", post_url="u", format=["릴스"], topic="트렌드")
        self.assertEqual(d.resolve_status(), "1차 분석")

    def test_resolve_status_incomplete(self):
        d = QuickCaptureData(account_name="a", post_url="u")
        self.assertEqual(d.resolve_status(), "미분석")

    def test_resolve_status_respects_explicit_value(self):
        d = QuickCaptureData(account_name="a", post_url="u", analysis_status="미분석")
        self.assertEqual(d.resolve_status(), "미분석")


class TestDeepAnalyzeData(unittest.TestCase):
    def test_valid_passes(self):
        d = DeepAnalyzeData(
            post_url="https://www.instagram.com/p/XXXXXXXX/",
            copy_patterns=["정보 격차", "선언·단정"],
            structure_types=["트렌드-추천"],
        )
        d.validate()

    def test_rejects_unknown_copy_pattern(self):
        d = DeepAnalyzeData(post_url="u", copy_patterns=["없는패턴"])
        with self.assertRaises(ValidationError):
            d.validate()

    def test_requires_post_url(self):
        with self.assertRaises(ValidationError):
            DeepAnalyzeData(post_url="").validate()

    def test_rejects_wrong_status(self):
        d = DeepAnalyzeData(post_url="u", analysis_status="1차 분석")
        with self.assertRaises(ValidationError):
            d.validate()


if __name__ == "__main__":
    unittest.main()
