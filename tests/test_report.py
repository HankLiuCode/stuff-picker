import unittest
from datetime import datetime, timedelta, timezone

from stuff_picker.model import AccountResult, Candidate, Filter, Post, Report
from stuff_picker.report import render

NOW = datetime(2026, 11, 29, 0, 12, tzinfo=timezone.utc)  # 08:12 in Taiwan


def candidate(post_id, is_new, caption="摺疊收納盒", likes=1240):
    p = Post(id=post_id, username="gadgettw", caption=caption,
             permalink=f"https://www.instagram.com/p/{post_id}/",
             image_url=f"https://cdn.example/{post_id}.jpg",
             posted_at=NOW - timedelta(days=3), likes=likes, comments=132)
    return Candidate(post=p, engagement_rate=4.123, is_new=is_new)


def report(**overrides):
    fields = dict(run_at=NOW, filter=Filter(min_likes=200, min_comments=40, max_age_days=14),
                  accounts_checked=42, candidates=[], unreadable=[])
    fields.update(overrides)
    return Report(**fields)


class RenderReportTest(unittest.TestCase):
    def test_new_product_candidates_appear_before_ones_shown_before(self):
        html = render(report(candidates=[candidate("NEW1", True), candidate("OLD1", False)]))

        self.assertLess(html.index("🆕 新發現"), html.index("/p/NEW1/"))
        self.assertLess(html.index("/p/NEW1/"), html.index("先前已出現"))
        self.assertLess(html.index("先前已出現"), html.index("/p/OLD1/"))

    def test_header_summarises_the_run_in_taiwan_time(self):
        html = render(report(candidates=[candidate("NEW1", True), candidate("OLD1", False)]))

        self.assertIn("2026-11-29 08:12", html)
        self.assertIn("檢查 42 個帳號", html)
        self.assertIn("符合條件 2 則", html)
        self.assertIn("新發現 1 則", html)
        self.assertIn("讚數 ≥ 200", html)
        self.assertIn("14 天內", html)

    def test_card_shows_counts_engagement_rate_and_age(self):
        html = render(report(candidates=[candidate("NEW1", True)]))

        self.assertIn("1,240", html)
        self.assertIn("132", html)
        self.assertIn("4.1%", html)
        self.assertIn("3 天前", html)
        self.assertIn("https://cdn.example/NEW1.jpg", html)

    def test_hidden_likes_are_shown_as_hidden_not_zero(self):
        html = render(report(candidates=[candidate("H1", True, likes=None)]))

        self.assertIn("讚數隱藏", html)

    def test_unreadable_accounts_are_listed_with_their_reason(self):
        broken = AccountResult("cutegadgets", None, [], "找不到帳號：可能已改名")

        html = render(report(unreadable=[broken]))

        self.assertIn("無法讀取的帳號 (1)", html)
        self.assertIn("@cutegadgets", html)
        self.assertIn("找不到帳號：可能已改名", html)

    def test_captions_cannot_inject_html(self):
        html = render(report(candidates=[candidate("X1", True, caption="<script>alert(1)</script>")]))

        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;", html)


if __name__ == "__main__":
    unittest.main()
