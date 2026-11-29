"""SQLite record of every Run and every post's counts at that moment."""

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    run_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS post_snapshots (
    run_id        INTEGER NOT NULL REFERENCES runs(id),
    post_id       TEXT NOT NULL,
    username      TEXT NOT NULL,
    caption       TEXT,
    permalink     TEXT,
    image_url     TEXT,
    posted_at     TEXT NOT NULL,
    likes         INTEGER,          -- NULL when like counts are hidden
    comments      INTEGER NOT NULL,
    followers     INTEGER,
    was_candidate INTEGER NOT NULL, -- 1 if it passed the Filter in this Run
    PRIMARY KEY (run_id, post_id)
);
CREATE INDEX IF NOT EXISTS idx_snapshots_candidate ON post_snapshots(post_id, was_candidate);
"""


class Store:
    def __init__(self, path):
        self.conn = sqlite3.connect(path)
        self.conn.executescript(SCHEMA)

    def start_run(self, run_at):
        cur = self.conn.execute("INSERT INTO runs (run_at) VALUES (?)", (run_at.isoformat(),))
        return cur.lastrowid

    def shown_before(self, post_id, run_id):
        """True if an earlier Run already showed this post as a Product Candidate."""
        row = self.conn.execute(
            "SELECT 1 FROM post_snapshots WHERE post_id = ? AND was_candidate = 1 AND run_id < ? LIMIT 1",
            (post_id, run_id),
        ).fetchone()
        return row is not None

    def record(self, run_id, post, followers, was_candidate):
        self.conn.execute(
            "INSERT OR REPLACE INTO post_snapshots VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (run_id, post.id, post.username, post.caption, post.permalink, post.image_url,
             post.posted_at.isoformat(), post.likes, post.comments, followers, int(was_candidate)),
        )

    def commit_and_close(self):
        self.conn.commit()
        self.conn.close()
