import unittest

from benchmark.config import Config
from benchmark.models import DeepAnalyzeData, QuickCaptureData
from benchmark.posts import PostNotFoundError, deep_analyze, quick_capture
from tests.fake_sheets import make_benchmark_sheets


def make_config() -> Config:
    return Config(
        spreadsheet_id="fake",
        google_credentials_path=None,
        google_credentials_json=None,
        accounts_sheet_name="Accounts",
        posts_sheet_name="Posts",
    )


class TestQuickCaptureFlow(unittest.TestCase):
    def setUp(self):
        self.api = make_benchmark_sheets()
        self.config = make_config()

    def test_appends_new_row_and_creates_account(self):
        data = QuickCaptureData(
            account_name="example_mag",
            post_url="https://www.instagram.com/p/ABC123/?igsh=xyz",
            format=["캐러셀"],
            slide_count=8,
            topic="보트슈즈 트렌드",
            content_type=["트렌드 설명", "제품 추천"],
            hook_type=["의외의 사실"],
            thumbnail_copy="요즘 다시 보이기 시작한 이 신발",
            likes=4200,
            comments=32,
            followers=82000,
        )
        result = quick_capture(self.api, self.config, data)

        self.assertEqual(result.post_id, "POST-001")
        self.assertEqual(result.account_id, "ACC-001")
        self.assertTrue(result.is_new_row)

        posts_rows = self.api.sheets["Posts"]
        self.assertEqual(len(posts_rows), 2)  # header + 1 data row
        headers = posts_rows[0]
        row = dict(zip(headers, posts_rows[1]))
        self.assertEqual(row["게시물 URL"], "https://www.instagram.com/p/ABC123/")
        self.assertEqual(row["포맷"], "캐러셀")
        self.assertEqual(row["콘텐츠 유형"], "트렌드 설명, 제품 추천")
        self.assertEqual(row["좋아요"], 4200)
        self.assertEqual(row["분석 상태"], "1차 분석")
        # formula columns must stay untouched
        self.assertEqual(row["경과일"], "")
        self.assertEqual(row["히트 등급"], "")

        accounts_rows = self.api.sheets["Accounts"]
        self.assertEqual(len(accounts_rows), 2)
        acc_row = dict(zip(accounts_rows[0], accounts_rows[1]))
        self.assertEqual(acc_row["계정명"], "example_mag")
        self.assertEqual(acc_row["Account ID"], "ACC-001")

    def test_second_post_same_account_reuses_account_id(self):
        quick_capture(
            self.api,
            self.config,
            QuickCaptureData(account_name="example_mag", post_url="https://www.instagram.com/p/AAA/", format=["릴스"], topic="t"),
        )
        result2 = quick_capture(
            self.api,
            self.config,
            QuickCaptureData(account_name="example_mag", post_url="https://www.instagram.com/p/BBB/", format=["릴스"], topic="t"),
        )
        self.assertEqual(result2.account_id, "ACC-001")
        self.assertEqual(result2.post_id, "POST-002")
        self.assertEqual(len(self.api.sheets["Accounts"]), 2)  # no duplicate account row

    def test_recapture_same_url_updates_not_duplicates(self):
        url = "https://www.instagram.com/p/DUPTEST/"
        quick_capture(
            self.api, self.config,
            QuickCaptureData(account_name="mag", post_url=url, format=["릴스"], topic="first", likes=100),
        )
        result = quick_capture(
            self.api, self.config,
            QuickCaptureData(account_name="mag", post_url=url, format=["릴스"], topic="updated", likes=500),
        )
        self.assertFalse(result.is_new_row)
        self.assertEqual(len(self.api.sheets["Posts"]), 2)  # still just 1 data row

        headers = self.api.sheets["Posts"][0]
        row = dict(zip(headers, self.api.sheets["Posts"][1]))
        self.assertEqual(row["콘텐츠 주제"], "updated")
        self.assertEqual(row["좋아요"], 500)

    def test_incomplete_capture_marks_unanalyzed(self):
        result = quick_capture(
            self.api, self.config,
            QuickCaptureData(account_name="mag", post_url="https://www.instagram.com/p/BARE/"),
        )
        headers = self.api.sheets["Posts"][0]
        row = dict(zip(headers, self.api.sheets["Posts"][1]))
        self.assertEqual(row["분석 상태"], "미분석")
        self.assertTrue(result.is_new_row)


class TestDeepAnalyzeFlow(unittest.TestCase):
    def setUp(self):
        self.api = make_benchmark_sheets()
        self.config = make_config()
        self.url = "https://www.instagram.com/p/DEEP123/"
        quick_capture(
            self.api, self.config,
            QuickCaptureData(account_name="mag", post_url=self.url, format=["캐러셀"], topic="topic", content_type=["트렌드 설명"]),
        )

    def test_updates_existing_row(self):
        deep_analyze(
            self.api, self.config,
            DeepAnalyzeData(
                post_url=self.url,
                copy_patterns=["정보 격차", "선언·단정"],
                structure_types=["트렌드-추천"],
                hook_mechanism="정답을 숨겨 다음 장을 넘기게 만든다.",
                digmore_application="아이디어",
            ),
        )
        headers = self.api.sheets["Posts"][0]
        row = dict(zip(headers, self.api.sheets["Posts"][1]))
        self.assertEqual(row["문구 패턴"], "정보 격차, 선언·단정")
        self.assertEqual(row["구조 유형"], "트렌드-추천")
        self.assertEqual(row["분석 상태"], "상세 분석")
        # factual field untouched
        self.assertEqual(row["콘텐츠 주제"], "topic")

    def test_missing_row_raises(self):
        with self.assertRaises(PostNotFoundError):
            deep_analyze(
                self.api, self.config,
                DeepAnalyzeData(post_url="https://www.instagram.com/p/NEVERCAPTURED/", copy_patterns=["질문형"]),
            )


if __name__ == "__main__":
    unittest.main()
