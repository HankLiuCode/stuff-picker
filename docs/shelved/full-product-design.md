# Shelved: full team product design

Status: **shelved 2026-11-29** in favour of a few-hours MVP. Resume from here if the MVP proves useful.
Vocabulary lives in `GLOSSARY.md`; the data-source decision is in `docs/adr/0001-official-instagram-api.md`.

## Settled decisions

- **Data source**: Instagram's official Graph API (Business Discovery). Only Business/Creator accounts can be watched. See ADR-0001.
- **Watchlist**: hand-maintained list of Source Accounts; no hashtag discovery (possible later feature).
- **Product Candidate**: one post that passes the Filter = one candidate, reviewed by a person. No automatic product identification.
- **Filter**: Criteria combined with AND — minimum likes, minimum comments, minimum Engagement Rate, maximum post age. One shared Filter (named Filters possibly later).
- **Hidden like counts**: posts from accounts that hide likes are excluded from like-based Criteria rather than guessed.
- **Account Status**: each Source Account shows a plain-language status when it can't be read (not a Business account, not found/renamed, etc.); a failing account is skipped, the run continues.
- **Users**: the Owner plus a few Team Members; shared and online, nothing to install; must be easy for non-technical people.
- **Instagram connection**: one-time guided setup by a technical person, using a non-expiring Meta system-user token. Users only see "connected ✅ / reconnect needed ⚠️".
- **Language**: Traditional Chinese UI, built so English can be added later.
- **Form**: a small mobile-friendly website — 動態 (Feed), 候選清單 (Shortlist), 設定 (Settings: Watchlist with Account Status, Filter as number boxes). Rejected: Google Sheet as UI (clunky images, no real buttons, poor on phones).
- **Schedule**: automatic daily check (8am Taiwan time) plus a 立即檢查 (check now) button.
- **Watchlist size**: ~100 accounts expected (fits in API rate limit of ~200 calls/hour).
- **Reviewing is per Team Member**: Shortlisted ⭐ / Dismissed ✖ marks are personal. Reviewing removes a candidate from *your* Feed only.
- **Shortlist**: team-wide, narrowable by a person selector ("starred by me / A / B").
- **Reviewed posts never return** to that person's Feed, even if they later take off (a "Trending" view is a possible later feature).

## Open questions (not yet answered)

Recommended answers in brackets.

- **Q19 Sign-in**: Google sign-in with an Owner-managed invite list? [yes]
- **Q20 Settings permissions**: Owner alone edits the Filter and invites; any Team Member edits the Watchlist? [yes]
- **Q21 Teammates' marks on Feed cards**: show "⭐ A, B" but never who Dismissed? [yes]
- **Q22 Undo**: un-star, and restore Dismissed posts via a 我略過的 page? [yes]
- **Q23 Aging out**: an unreviewed candidate disappears from the Feed once it no longer passes the post-age Criterion; Shortlisted ones stay? [yes]
- **Q24 New Team Member**: their Feed starts with every current Product Candidate? [yes]

## Possible later features

Hashtag discovery · named Filters · Trending (fast-growing Reviewed posts) · English UI · selling it to other sellers.
