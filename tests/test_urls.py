import unittest

from benchmark.urls import normalize_instagram_url


class TestNormalizeInstagramUrl(unittest.TestCase):
    def test_strips_query_and_fragment(self):
        self.assertEqual(
            normalize_instagram_url("https://www.instagram.com/p/ABC123/?igsh=xyz&utm_source=ig"),
            "https://www.instagram.com/p/ABC123/",
        )

    def test_adds_trailing_slash(self):
        self.assertEqual(
            normalize_instagram_url("https://www.instagram.com/p/ABC123"),
            "https://www.instagram.com/p/ABC123/",
        )

    def test_forces_www_host(self):
        self.assertEqual(
            normalize_instagram_url("https://instagram.com/reel/XYZ789/"),
            "https://www.instagram.com/reel/XYZ789/",
        )

    def test_equivalent_urls_normalize_identically(self):
        a = normalize_instagram_url("https://www.instagram.com/p/ABC123/?utm_source=ig")
        b = normalize_instagram_url("https://instagram.com/p/ABC123")
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
