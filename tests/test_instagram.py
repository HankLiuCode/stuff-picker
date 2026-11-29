import unittest
from datetime import datetime, timezone
from urllib.parse import parse_qs, urlparse

from stuff_picker.instagram import make_fetcher


class FakeGraphApi:
    """Stands in for HTTP: returns a canned (status, json) and remembers the URL asked for."""

    def __init__(self, status, body):
        self.status, self.body = status, body
        self.urls = []

    def __call__(self, url):
        self.urls.append(url)
        return self.status, self.body


def api_error(code, subcode=None, message="error"):
    err = {"message": message, "type": "OAuthException", "code": code}
    if subcode:
        err["error_subcode"] = subcode
    return {"error": err}


GADGET_RESPONSE = {
    "business_discovery": {
        "followers_count": 12000,
        "media": {
            "data": [
                {
                    "id": "17900001",
                    "caption": "摺疊收納盒 #收納",
                    "like_count": 1240,
                    "comments_count": 132,
                    "timestamp": "2026-11-26T09:30:00+0000",
                    "permalink": "https://www.instagram.com/p/ABC/",
                    "media_type": "IMAGE",
                    "media_url": "https://cdn.example/abc.jpg",
                }
            ]
        },
        "id": "999",
    },
    "id": "111",
}


class InstagramFetcherTest(unittest.TestCase):
    def test_readable_business_account_becomes_posts_with_counts(self):
        api = FakeGraphApi(200, GADGET_RESPONSE)
        fetch = make_fetcher(ig_user_id="111", access_token="TOKEN", http_get=api)

        account = fetch("gadgettw")

        self.assertIsNone(account.problem)
        self.assertEqual(account.followers, 12000)
        [p] = account.posts
        self.assertEqual(p.id, "17900001")
        self.assertEqual(p.username, "gadgettw")
        self.assertEqual(p.caption, "摺疊收納盒 #收納")
        self.assertEqual((p.likes, p.comments), (1240, 132))
        self.assertEqual(p.posted_at, datetime(2026, 11, 26, 9, 30, tzinfo=timezone.utc))
        self.assertEqual(p.permalink, "https://www.instagram.com/p/ABC/")
        self.assertEqual(p.image_url, "https://cdn.example/abc.jpg")

        query = parse_qs(urlparse(api.urls[0]).query)
        self.assertIn("business_discovery.username(gadgettw)", query["fields"][0])
        self.assertEqual(query["access_token"], ["TOKEN"])

    def test_api_errors_become_plain_language_account_status(self):
        cases = [
            ("not found / not business", 400, api_error(110, 2207013), "找不到帳號"),
            ("token expired", 400, api_error(190), "存取權杖"),
            ("rate limited", 400, api_error(4), "使用上限"),
            ("anything else", 500, api_error(2, message="Service temporarily unavailable"),
             "Service temporarily unavailable"),
        ]
        for name, status, body, expected_phrase in cases:
            with self.subTest(name):
                fetch = make_fetcher("111", "TOKEN", http_get=FakeGraphApi(status, body))

                account = fetch("cutegadgets")

                self.assertIn(expected_phrase, account.problem)
                self.assertEqual(account.posts, [])

    def test_video_post_has_no_image_and_hidden_likes_stay_unknown(self):
        body = {"business_discovery": {"followers_count": 500, "media": {"data": [{
            "id": "v1", "comments_count": 7, "timestamp": "2026-11-28T00:00:00+0000",
            "permalink": "https://www.instagram.com/reel/V1/", "media_type": "VIDEO",
            "media_url": "https://cdn.example/v1.mp4",
        }]}}}

        [p] = make_fetcher("111", "TOKEN", http_get=FakeGraphApi(200, body))("petjoy").posts

        self.assertIsNone(p.image_url)
        self.assertIsNone(p.likes)
        self.assertEqual(p.caption, "")

    def test_network_failure_becomes_account_status(self):
        def offline(url):
            raise OSError("Network is unreachable")

        account = make_fetcher("111", "TOKEN", http_get=offline)("gadgettw")

        self.assertIn("網路", account.problem)


if __name__ == "__main__":
    unittest.main()
