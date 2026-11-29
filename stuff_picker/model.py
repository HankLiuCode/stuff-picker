"""Domain types. Vocabulary follows GLOSSARY.md."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Post:
    id: str
    username: str
    caption: str
    permalink: str
    image_url: Optional[str]
    posted_at: datetime
    likes: Optional[int]  # None when the Source Account hides like counts
    comments: int


@dataclass(frozen=True)
class AccountResult:
    """What one Run learned about one Source Account."""

    username: str
    followers: Optional[int]
    posts: list
    problem: Optional[str]  # plain-language Account Status when unreadable


@dataclass(frozen=True)
class Filter:
    """A set of Criteria; a Criterion left as None is switched off."""

    min_likes: Optional[int] = None
    min_comments: Optional[int] = None
    min_engagement_rate: Optional[float] = None  # percent, e.g. 2.0 means 2%
    max_age_days: Optional[int] = None


@dataclass(frozen=True)
class Candidate:
    post: Post
    engagement_rate: Optional[float]  # percent
    is_new: bool


@dataclass
class Report:
    run_at: datetime
    filter: Filter
    accounts_checked: int
    candidates: list = field(default_factory=list)
    unreadable: list = field(default_factory=list)  # AccountResult with a problem
