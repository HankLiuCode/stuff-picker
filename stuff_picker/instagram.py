"""Adapter for Instagram's Graph API Business Discovery (see docs/adr/0001)."""

import json
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import urlencode

from .model import AccountResult, Post

GRAPH_URL = "https://graph.facebook.com/v21.0"
POSTS_PER_ACCOUNT = 25
MEDIA_FIELDS = "id,caption,like_count,comments_count,timestamp,permalink,media_type,media_url"


def make_fetcher(ig_user_id, access_token, http_get=None):
    """Return `fetch(username) -> AccountResult` reading through our own IG Business account."""
    http_get = http_get or _urllib_get

    def fetch(username):
        fields = (
            f"business_discovery.username({username})"
            f"{{followers_count,media.limit({POSTS_PER_ACCOUNT}){{{MEDIA_FIELDS}}}}}"
        )
        url = f"{GRAPH_URL}/{ig_user_id}?" + urlencode({"fields": fields, "access_token": access_token})
        try:
            _status, body = http_get(url)
        except OSError:
            return _unreadable(username, "網路連線失敗，請檢查網路後再試一次")
        if "error" in body or "business_discovery" not in body:
            return _unreadable(username, _explain(body.get("error", {})))
        discovery = body["business_discovery"]
        posts = [_to_post(m, username) for m in discovery.get("media", {}).get("data", [])]
        return AccountResult(username=username, followers=discovery.get("followers_count"),
                             posts=posts, problem=None)

    return fetch


RATE_LIMIT_CODES = {4, 17, 32, 613}


def _explain(error):
    """Turn a Graph API error into a plain-language Account Status."""
    code, subcode = error.get("code"), error.get("error_subcode")
    if code == 110 or subcode == 2207013:
        return "找不到帳號：可能已改名、已刪除，或不是商業／創作者帳號"
    if code == 190:
        return "Instagram 連線已失效：請依照 SETUP.md 重新設定存取權杖 (access token)"
    if code in RATE_LIMIT_CODES:
        return "已達 Instagram 使用上限：請約一小時後再試"
    return "無法讀取：" + error.get("message", "Instagram 回傳了無法辨識的回應")


def _unreadable(username, problem):
    return AccountResult(username=username, followers=None, posts=[], problem=problem)


def _to_post(media, username):
    return Post(
        id=media["id"],
        username=username,
        caption=media.get("caption", ""),
        permalink=media.get("permalink", ""),
        # A VIDEO's media_url is the video file itself, which can't be shown as an image.
        image_url=None if media.get("media_type") == "VIDEO" else media.get("media_url"),
        posted_at=datetime.strptime(media["timestamp"], "%Y-%m-%dT%H:%M:%S%z"),
        likes=media.get("like_count"),
        comments=media.get("comments_count", 0),
    )


def _urllib_get(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except ValueError:
            return e.code, {}
