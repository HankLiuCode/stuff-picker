"""Render a Run's Report as a self-contained Traditional Chinese HTML page."""

from datetime import timedelta, timezone
from html import escape

TAIWAN = timezone(timedelta(hours=8))


def render(report):
    new = [c for c in report.candidates if c.is_new]
    old = [c for c in report.candidates if not c.is_new]
    run_at = report.run_at.astimezone(TAIWAN).strftime("%Y-%m-%d %H:%M")

    parts = [
        "<!doctype html><html lang='zh-Hant'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        f"<title>選品報告 {run_at}</title><style>{CSS}</style></head><body>",
        "<header>",
        f"<h1>Stuff Picker 選品報告 <small>{run_at}</small></h1>",
        f"<p class='summary'>檢查 {report.accounts_checked} 個帳號 · 符合條件 {len(report.candidates)} 則"
        f" · 🆕 新發現 {len(new)} 則</p>",
        f"<p class='filter'>條件：{escape(_describe_filter(report.filter))}</p>",
        "</header><main>",
        f"<h2>🆕 新發現 ({len(new)})</h2>",
        _cards(new, report.run_at) if new else "<p class='empty'>這次沒有新發現。</p>",
    ]
    if old:
        parts += [f"<h2>先前已出現 ({len(old)})</h2>", _cards(old, report.run_at)]
    if report.unreadable:
        parts += [f"<h2>⚠️ 無法讀取的帳號 ({len(report.unreadable)})</h2><ul class='unreadable'>"]
        parts += [f"<li><b>@{escape(a.username)}</b> — {escape(a.problem)}</li>" for a in report.unreadable]
        parts += ["</ul>"]
    parts += ["</main></body></html>"]
    return "\n".join(parts)


def _describe_filter(f):
    criteria = []
    if f.min_likes is not None:
        criteria.append(f"讚數 ≥ {f.min_likes:,}")
    if f.min_comments is not None:
        criteria.append(f"留言 ≥ {f.min_comments:,}")
    if f.min_engagement_rate is not None:
        criteria.append(f"互動率 ≥ {f.min_engagement_rate:g}%")
    if f.max_age_days is not None:
        criteria.append(f"{f.max_age_days} 天內")
    return " · ".join(criteria) or "無（顯示全部貼文）"


def _cards(candidates, run_at):
    return "<div class='grid'>" + "".join(_card(c, run_at) for c in candidates) + "</div>"


def _card(c, run_at):
    p = c.post
    if p.image_url:
        image = f"<img src='{escape(p.image_url)}' alt='' loading='lazy' referrerpolicy='no-referrer'>"
    else:
        image = "<div class='noimg'>🎬 影片</div>"
    likes = f"❤ {p.likes:,}" if p.likes is not None else "❤ 讚數隱藏"
    rate = f"互動率 {c.engagement_rate:.1f}%" if c.engagement_rate is not None else "互動率 —"
    days = (run_at - p.posted_at).days
    age = "今天" if days <= 0 else f"{days} 天前"
    return (
        f"<article class='card'>"
        f"<a href='{escape(p.permalink)}' target='_blank' rel='noopener'>{image}</a>"
        f"<div class='body'>"
        f"<div class='who'>@{escape(p.username)}</div>"
        f"<p class='caption' title='{escape(p.caption)}'>{escape(p.caption)}</p>"
        f"<div class='stats'><span>{likes}</span><span>💬 {p.comments:,}</span>"
        f"<span>{rate}</span><span>{age}</span></div>"
        f"<a class='open' href='{escape(p.permalink)}' target='_blank' rel='noopener'>在 IG 開啟 ↗</a>"
        f"</div></article>"
    )


CSS = """
:root { color-scheme: light dark; --bg:#f6f6f4; --fg:#1d1d1b; --muted:#6b6b66; --card:#fff; --line:#e4e4df; --accent:#c2410c; }
@media (prefers-color-scheme: dark) { :root { --bg:#161615; --fg:#ececea; --muted:#9a9a94; --card:#20201e; --line:#33332f; --accent:#fb923c; } }
* { box-sizing: border-box; }
body { margin:0; font-family: system-ui, "PingFang TC", "Noto Sans TC", "Microsoft JhengHei", sans-serif; background:var(--bg); color:var(--fg); }
header { padding:24px 20px 8px; max-width:1200px; margin:0 auto; }
h1 { margin:0 0 6px; font-size:1.4rem; } h1 small { font-weight:400; color:var(--muted); font-size:1rem; margin-left:6px; }
.summary { margin:0 0 4px; font-weight:600; } .filter { margin:0; color:var(--muted); font-size:.9rem; }
main { max-width:1200px; margin:0 auto; padding:0 20px 40px; }
h2 { font-size:1.1rem; margin:28px 0 12px; padding-bottom:6px; border-bottom:1px solid var(--line); }
.grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(220px, 1fr)); gap:14px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:10px; overflow:hidden; display:flex; flex-direction:column; }
.card img, .noimg { width:100%; aspect-ratio:1; object-fit:cover; display:block; background:var(--line); }
.noimg { display:flex; align-items:center; justify-content:center; color:var(--muted); font-size:1.1rem; }
.body { padding:10px 12px 12px; display:flex; flex-direction:column; gap:6px; flex:1; }
.who { font-weight:600; font-size:.9rem; }
.caption { margin:0; font-size:.88rem; line-height:1.4; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
.stats { display:flex; flex-wrap:wrap; gap:4px 10px; font-size:.82rem; color:var(--muted); font-variant-numeric:tabular-nums; }
.open { margin-top:auto; color:var(--accent); text-decoration:none; font-size:.88rem; font-weight:600; }
.empty { color:var(--muted); }
.unreadable { padding-left:20px; line-height:1.8; }
"""
