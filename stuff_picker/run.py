"""One Run: check every Source Account on the Watchlist and pick Product Candidates."""

from datetime import timedelta

from .model import Candidate, Report
from .store import Store


def run(watchlist, filter, fetch, db_path, now):
    """Check each Source Account with `fetch(username) -> AccountResult`, record the Run, return a Report."""
    report = Report(run_at=now, filter=filter, accounts_checked=len(watchlist))
    store = Store(db_path)
    try:
        run_id = store.start_run(now)
        for username in watchlist:
            account = fetch(username)
            if account.problem:
                report.unreadable.append(account)
                continue
            for post in account.posts:
                rate = _engagement_rate(post, account.followers)
                passes = _passes(post, rate, filter, now)
                if passes:
                    is_new = not store.shown_before(post.id, run_id)
                    report.candidates.append(Candidate(post=post, engagement_rate=rate, is_new=is_new))
                store.record(run_id, post, account.followers, passes)
    finally:
        store.commit_and_close()
    report.candidates.sort(key=lambda c: (not c.is_new, -c.post.posted_at.timestamp()))
    return report


def _engagement_rate(post, followers):
    if post.likes is None or not followers:
        return None
    return (post.likes + post.comments) / followers * 100


def _passes(post, rate, f, now):
    # Hidden like counts are unknown, so a like-based Criterion excludes the post.
    if f.min_likes is not None and (post.likes is None or post.likes < f.min_likes):
        return False
    if f.min_comments is not None and post.comments < f.min_comments:
        return False
    if f.min_engagement_rate is not None and (rate is None or rate < f.min_engagement_rate):
        return False
    if f.max_age_days is not None and now - post.posted_at > timedelta(days=f.max_age_days):
        return False
    return True
