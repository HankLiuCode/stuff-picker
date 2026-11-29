import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from stuff_picker.model import AccountResult, Filter, Post
from stuff_picker.run import run

NOW = datetime(2026, 11, 29, 8, 0, tzinfo=timezone.utc)


def post(post_id, likes=500, comments=50, days_ago=1, username="gadgettw"):
    return Post(
        id=post_id,
        username=username,
        caption="摺疊收納盒",
        permalink=f"https://www.instagram.com/p/{post_id}/",
        image_url=f"https://cdn.example/{post_id}.jpg",
        posted_at=NOW - timedelta(days=days_ago),
        likes=likes,
        comments=comments,
    )


def readable(username, posts, followers=10_000):
    return AccountResult(username=username, followers=followers, posts=posts, problem=None)


class FakeInstagram:
    def __init__(self, accounts):
        self.accounts = accounts

    def __call__(self, username):
        return self.accounts[username]


class RunTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "stuff-picker.db")

    def tearDown(self):
        self.tmp.cleanup()

    def test_post_passing_the_filter_on_first_run_is_a_new_product_candidate(self):
        fetch = FakeInstagram({"gadgettw": readable("gadgettw", [post("p1")])})

        report = run(["gadgettw"], Filter(min_likes=200), fetch, self.db_path, NOW)

        self.assertEqual([c.post.id for c in report.candidates], ["p1"])
        self.assertTrue(report.candidates[0].is_new)

    def test_post_must_meet_every_criterion_to_be_a_product_candidate(self):
        posts = [
            post("ok", likes=300, comments=50, days_ago=3),
            post("few-likes", likes=150, comments=50, days_ago=3),
            post("few-comments", likes=300, comments=10, days_ago=3),
            post("too-old", likes=300, comments=50, days_ago=20),
        ]
        fetch = FakeInstagram({"gadgettw": readable("gadgettw", posts)})
        f = Filter(min_likes=200, min_comments=40, max_age_days=14)

        report = run(["gadgettw"], f, fetch, self.db_path, NOW)

        self.assertEqual([c.post.id for c in report.candidates], ["ok"])

    def test_engagement_rate_is_likes_plus_comments_over_followers(self):
        # 300 + 100 = 400 interactions on 10,000 followers -> 4.0%
        # 100 +  50 = 150 interactions on 10,000 followers -> 1.5%
        posts = [post("hot", likes=300, comments=100), post("meh", likes=100, comments=50)]
        fetch = FakeInstagram({"gadgettw": readable("gadgettw", posts, followers=10_000)})

        report = run(["gadgettw"], Filter(min_engagement_rate=2.0), fetch, self.db_path, NOW)

        self.assertEqual([c.post.id for c in report.candidates], ["hot"])
        self.assertAlmostEqual(report.candidates[0].engagement_rate, 4.0)

    def test_post_with_hidden_likes_is_excluded_by_like_based_criteria_only(self):
        fetch = FakeInstagram({"gadgettw": readable("gadgettw", [post("hidden", likes=None, comments=90)])})

        by_likes = run(["gadgettw"], Filter(min_likes=200), fetch, self.db_path, NOW)
        by_rate = run(["gadgettw"], Filter(min_engagement_rate=0.1), fetch, self.db_path, NOW)
        by_comments = run(["gadgettw"], Filter(min_comments=40), fetch, self.db_path, NOW)

        self.assertEqual(by_likes.candidates, [])
        self.assertEqual(by_rate.candidates, [])
        self.assertEqual([c.post.id for c in by_comments.candidates], ["hidden"])

    def test_unreadable_account_is_reported_and_the_run_continues(self):
        broken = AccountResult(username="cutegadgets", followers=None, posts=[], problem="找不到帳號")
        fetch = FakeInstagram({
            "cutegadgets": broken,
            "gadgettw": readable("gadgettw", [post("p1")]),
        })

        report = run(["cutegadgets", "gadgettw"], Filter(), fetch, self.db_path, NOW)

        self.assertEqual([a.username for a in report.unreadable], ["cutegadgets"])
        self.assertEqual(report.unreadable[0].problem, "找不到帳號")
        self.assertEqual([c.post.id for c in report.candidates], ["p1"])

    def test_product_candidate_shown_by_an_earlier_run_is_not_new(self):
        first = FakeInstagram({"gadgettw": readable("gadgettw", [post("p1")])})
        run(["gadgettw"], Filter(), first, self.db_path, NOW)

        second = FakeInstagram({"gadgettw": readable("gadgettw", [post("p1"), post("p2")])})
        report = run(["gadgettw"], Filter(), second, self.db_path, NOW + timedelta(days=1))

        is_new = {c.post.id: c.is_new for c in report.candidates}
        self.assertEqual(is_new, {"p1": False, "p2": True})

    def test_post_that_failed_the_filter_earlier_is_new_when_it_first_passes(self):
        run(["gadgettw"], Filter(min_likes=200),
            FakeInstagram({"gadgettw": readable("gadgettw", [post("p1", likes=150)])}),
            self.db_path, NOW)

        report = run(["gadgettw"], Filter(min_likes=200),
                     FakeInstagram({"gadgettw": readable("gadgettw", [post("p1", likes=900)])}),
                     self.db_path, NOW + timedelta(days=1))

        self.assertTrue(report.candidates[0].is_new)

    def test_new_product_candidates_come_first_then_newest_post_first(self):
        run(["gadgettw"], Filter(),
            FakeInstagram({"gadgettw": readable("gadgettw", [post("old-shown", days_ago=1)])}),
            self.db_path, NOW)

        posts = [post("old-shown", days_ago=1), post("new-older", days_ago=5), post("new-newer", days_ago=2)]
        report = run(["gadgettw"], Filter(),
                     FakeInstagram({"gadgettw": readable("gadgettw", posts)}),
                     self.db_path, NOW + timedelta(days=1))

        self.assertEqual([c.post.id for c in report.candidates], ["new-newer", "new-older", "old-shown"])


if __name__ == "__main__":
    unittest.main()
