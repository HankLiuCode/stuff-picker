"""Stuff Picker: check the Watchlist and open a report of Product Candidates.

Usage:  python3 pick.py [--settings settings.ini] [--no-open]
"""

import argparse
import sys
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

from stuff_picker.instagram import make_fetcher
from stuff_picker.report import TAIWAN, render
from stuff_picker.run import run
from stuff_picker.settings import SettingsError, load_settings

HERE = Path(__file__).resolve().parent


def main(argv=None):
    args = _parse_args(argv)
    try:
        settings = load_settings(args.settings)
    except SettingsError as e:
        print(f"設定錯誤：{e}", file=sys.stderr)
        return 1

    fetch_account = make_fetcher(settings.ig_user_id, settings.access_token)

    def fetch(username):
        print(f"  檢查 @{username} …", flush=True)
        return fetch_account(username)

    now = datetime.now(timezone.utc)
    print(f"開始檢查 {len(settings.watchlist)} 個帳號")
    report = run(settings.watchlist, settings.filter, fetch, str(HERE / "stuff-picker.db"), now)

    reports_dir = HERE / "reports"
    reports_dir.mkdir(exist_ok=True)
    out = reports_dir / (now.astimezone(TAIWAN).strftime("%Y-%m-%d-%H%M%S") + ".html")
    out.write_text(render(report), encoding="utf-8")

    new = sum(c.is_new for c in report.candidates)
    print(f"完成：{report.accounts_checked} 個帳號，{len(report.candidates)} 則符合，"
          f"{new} 則新發現，{len(report.unreadable)} 個帳號無法讀取 → {out.relative_to(HERE)}")
    if not args.no_open:
        webbrowser.open(out.as_uri())
    return 0


def _parse_args(argv):
    parser = argparse.ArgumentParser(description="Stuff Picker 選品工具")
    parser.add_argument("--settings", default=str(HERE / "settings.ini"), help="設定檔路徑")
    parser.add_argument("--no-open", action="store_true", help="完成後不要自動開啟瀏覽器")
    return parser.parse_args(argv)


if __name__ == "__main__":
    sys.exit(main())
