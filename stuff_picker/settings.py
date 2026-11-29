"""Read settings.ini into the Watchlist, Filter and Instagram credentials."""

import configparser
from dataclasses import dataclass

from .model import Filter


class SettingsError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    ig_user_id: str
    access_token: str
    watchlist: list
    filter: Filter


def load_settings(path):
    parser = configparser.ConfigParser(interpolation=None)  # allow "2%" values
    if not parser.read(path, encoding="utf-8"):
        raise SettingsError(
            f"找不到設定檔 {path}。請先複製 settings.example.ini 並改名為 settings.ini。"
        )

    ig_user_id = parser.get("instagram", "ig_user_id", fallback="").strip()
    access_token = parser.get("instagram", "access_token", fallback="").strip()
    if not ig_user_id or not access_token:
        raise SettingsError("settings.ini 的 [instagram] 還沒填好 ig_user_id 和 access_token，請參考 SETUP.md。")

    raw = parser.get("watchlist", "accounts", fallback="")
    watchlist = []
    for line in raw.splitlines():
        name = line.strip().lstrip("@")
        if name and name not in watchlist:
            watchlist.append(name)
    if not watchlist:
        raise SettingsError("settings.ini 的 [watchlist] 沒有任何帳號，請一行填一個帳號。")

    f = Filter(
        min_likes=_number(parser, "min_likes", int),
        min_comments=_number(parser, "min_comments", int),
        min_engagement_rate=_number(parser, "min_engagement_rate", float),
        max_age_days=_number(parser, "max_age_days", int),
    )
    return Settings(ig_user_id, access_token, watchlist, f)


def _number(parser, key, kind):
    raw = parser.get("filter", key, fallback="").strip().rstrip("%")
    if not raw:
        return None
    try:
        return kind(raw.replace(",", ""))
    except ValueError:
        raise SettingsError(f"settings.ini 的 [filter] {key} = {raw!r} 不是數字。")
