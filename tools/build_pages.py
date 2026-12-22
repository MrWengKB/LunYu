#!/usr/bin/env python3
"""由 data/analects.json 生成 index.html 與二十個篇頁（01.html–20.html）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = json.loads((ROOT / "data/analects.json").read_text(encoding="utf-8"))["books"]


CREDIT = """
  <footer class="site-footer">原文與注疏錄自<a href="http://ctext.org/zh">中國哲學書電子化計劃</a>；現代文：中國哲學書電子化計劃網站（本站有校改）；英譯：James Legge, <cite>The Chinese Classics</cite>, Vol. 1 (1861)。</footer>"""


def page(title, book, crumb, body, footer=""):
    attr = f' data-book="{book}"' if book else ""
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="《論語》二十篇繁體中文閱讀網站，非一級字附漢語拼音。">
  <link rel="icon" href="favicon.ico" sizes="48x48">
  <link rel="icon" type="image/svg+xml" href="favicon.svg">
  <link rel="apple-touch-icon" href="favicon.png">
  <link rel="stylesheet" href="style.css">
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-LVJJ4GY9FC"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-LVJJ4GY9FC');
  </script>
</head>
<body{attr}>
  <header class="topbar">
    <div class="breadcrumb">{crumb}</div>
    <div class="topbar-controls">
      <button type="button" class="ctrl-btn active" id="pinyinBtn" aria-pressed="true">注音</button>
      <button type="button" class="ctrl-btn" id="fontDownBtn" title="縮小字體">A-</button>
      <button type="button" class="ctrl-btn" id="fontUpBtn" title="放大字體">A+</button>
    </div>
  </header>
  <main class="content-wrap">
{body}
  </main>{footer}
  <script src="js/app.js"></script>
</body>
</html>
"""


def nav(book, label, cls):
    if not book:
        return f'<span class="nav-btn {cls} disabled">{label}</span>'
    return f'<a class="nav-btn {cls}" href="{book["id"]:02d}.html">{label}<span class="nav-name py">{book["title"]}</span></a>'


cards = "\n".join(
    f'      <a class="overview-card" href="{b["id"]:02d}.html"><span class="card-num">第 {b["id"]} 篇</span><span class="card-name py">{b["title"]}</span></a>'
    for b in BOOKS
)
home = f"""    <header class="page-header"><h1 class="home-title"><img src="img/title.svg" width="1539" height="763" alt="論語"></h1><p class="page-kicker">二十篇</p></header>
    <nav class="overview-grid" aria-label="篇目">
{cards}
    </nav>"""
(ROOT / "index.html").write_text(page("論語", None, "論語 · 篇目", home), encoding="utf-8")

for i, b in enumerate(BOOKS):
    prev = BOOKS[i - 1] if i else None
    nxt = BOOKS[i + 1] if i + 1 < len(BOOKS) else None
    body = f"""    <header class="page-header"><p class="page-kicker">第 {b["id"]} 篇</p><h1 class="page-title py">{b["title"]}</h1></header>
    <div id="chapters"><noscript>本站需啟用 JavaScript 才能顯示章節。</noscript></div>
    <nav class="page-nav" aria-label="上下篇">
      {nav(prev, "← 上一篇", "prev")}
      <a class="nav-btn home" href="./">篇目</a>
      {nav(nxt, "下一篇 →", "next")}
    </nav>"""
    crumb = f'<a href="./">論語</a><span class="sep">›</span><strong>{b["title"]}</strong>'
    (ROOT / f'{b["id"]:02d}.html').write_text(page(f'{b["title"]} — 論語', b["id"], crumb, body, CREDIT if b["chapters"] else ""), encoding="utf-8")
