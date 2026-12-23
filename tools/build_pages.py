#!/usr/bin/env python3
"""由 data/analects.json、data/kongzi.json、data/about.json 生成首頁、二十個篇頁、關於《論語》頁、孔子生平頁與凡例頁。"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = json.loads((ROOT / "data/analects.json").read_text(encoding="utf-8"))["books"]


CREDIT = """原文與注疏錄自<a href="http://ctext.org/zh">中國哲學書電子化計劃</a>；現代文：中國哲學書電子化計劃網站（本站有校改）；英譯：James Legge, <cite>The Chinese Classics</cite>, Vol. 1 (1861)。<br>"""
FANLI_LINK = '<a href="fanli.html">凡例</a>'

CONTROLS = """
    <div class="topbar-controls">
      <button type="button" class="ctrl-btn active" id="pinyinBtn" aria-pressed="true">注音</button>
      <button type="button" class="ctrl-btn" id="fontDownBtn" title="縮小字體">A-</button>
      <button type="button" class="ctrl-btn" id="fontUpBtn" title="放大字體">A+</button>
    </div>"""


def page(title, book, crumb, body, footer=FANLI_LINK, controls=CONTROLS, script=True, pinyin=None):
    attr = f' data-book="{book}"' if book else ""
    if pinyin:
        attr += f' data-pinyin="{pinyin}"'
    js = '\n  <script src="js/app.js"></script>' if script else ""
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
    window['ga-disable-' + (location.hostname.endsWith('mrwengkb.com') ? 'G-LVJJ4GY9FC' : 'G-LTPG53P95H')] = true;gtag('config', 'G-LVJJ4GY9FC');
  </script>
</head>
<body{attr}>
  <header class="topbar">
    <div class="breadcrumb">{crumb}</div>{controls}
  </header>
  <main class="content-wrap">
{body}
  </main>
  <footer class="site-footer">{footer}</footer>{js}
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
    </nav>
    <a class="overview-card life-card" href="about.html"><span class="card-num">維基百科</span><span class="card-name">關於《論語》</span></a>
    <a class="overview-card life-card" href="kongzi.html"><span class="card-num">維基百科 ·《史記·孔子世家》</span><span class="card-name">孔子生平</span></a>"""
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
    (ROOT / f'{b["id"]:02d}.html').write_text(page(f'{b["title"]} — 論語', b["id"], crumb, body, CREDIT + FANLI_LINK if b["chapters"] else FANLI_LINK), encoding="utf-8")

# 關於《論語》
ABOUT = json.loads((ROOT / "data/about.json").read_text(encoding="utf-8"))
ABOUT_URL = "https://zh.wikipedia.org/zh-tw/%E8%AE%BA%E8%AF%AD"
rows, toc = [], ['<a href="#a0">序言</a>']
for t, x in ABOUT["blocks"]:
    if t in ("ol", "ul"):
        start = ' start="21"' if x[0].startswith("知道") else ""
        items = "".join(f"<li>{escape(v, quote=False)}</li>" for v in x)
        rows.append(f"      <{t}{start}>{items}</{t}>")
    elif t == "h2":
        rows.append(f'      <h3 id="a{len(toc)}">{escape(x, quote=False)}</h3>')
        toc.append(f'<a href="#a{len(toc)}">{escape(x, quote=False)}</a>')
    else:
        tag = "h4" if t == "h3" else "p"
        rows.append(f"      <{tag}>{escape(x, quote=False)}</{tag}>")
body = f"""    <header class="page-header"><p class="page-kicker">維基百科</p><h1 class="page-title">關於《論語》</h1></header>
    <section class="life-section wiki" id="a0">
      <p class="source-note">節錄自中文維基百科<a href="{ABOUT_URL}" target="_blank" rel="noopener">〈論語〉條目</a>序言及〈流傳〉、〈結構〉、〈著名注疏〉、〈考古發現〉各節，已移除資訊框、圖片與註腳，並校改個別文字。本頁文字依 CC BY-SA 4.0 授權（creativecommons.org/licenses/by-sa/4.0/）。</p>
      <nav class="wiki-toc" aria-label="本頁分節">{"".join(toc)}</nav>
{chr(10).join(rows)}
    </section>
    <nav class="page-nav"><a class="nav-btn home" href="./">篇目</a></nav>"""
crumb = '<a href="./">論語</a><span class="sep">›</span><strong>關於《論語》</strong>'
back = """
    <div class="topbar-controls"><a class="ctrl-btn" href="./">返回篇目</a></div>"""
(ROOT / "about.html").write_text(page("關於《論語》 — 論語", None, crumb, body, FANLI_LINK, back, False), encoding="utf-8")

# 孔子生平
LIFE = json.loads((ROOT / "data/kongzi.json").read_text(encoding="utf-8"))
WIKI_URL = "https://zh.wikipedia.org/zh-tw/%E5%AD%94%E5%AD%90"
TAGS = {"h2": "h3", "h3": "h4", "h4": "h5", "p": "p"}
rows, toc = [], []
for t, x in LIFE["wiki"]["blocks"]:
    anchor = ""
    if t == "h2":
        anchor = f' id="w{len(toc) + 1}"'
        toc.append(f'<a href="#w{len(toc) + 1}">{escape(x, quote=False)}</a>')
    rows.append(f"      <{TAGS[t]}{anchor}>{escape(x, quote=False)}</{TAGS[t]}>")
wiki = "\n".join(rows)
toc = "".join(toc)
shiji = "\n".join(
    f'      <div class="shiji-para" id="p{n}"><span class="chapter-num">{n}</span><p class="chapter-text py">{escape(x, quote=False)}</p></div>'
    for n, x in enumerate(LIFE["shiji"], 1)
)
body = f"""    <header class="page-header"><p class="page-kicker">維基百科 · 史記</p><h1 class="page-title">孔子生平</h1></header>
    <nav class="jump" aria-label="本頁目次"><a class="ctrl-btn" href="#wiki">維基百科</a><a class="ctrl-btn" href="#shiji">史記·孔子世家</a></nav>
    <section class="life-section wiki" id="wiki">
      <h2>維基百科</h2>
      <p class="source-note">節錄自中文維基百科<a href="{WIKI_URL}" target="_blank" rel="noopener">〈孔子〉條目</a>序言及〈家世〉至〈崇拜〉等十三節，已移除資訊框、圖片與註腳，並校改個別文字。本節文字依 CC BY-SA 4.0 授權（creativecommons.org/licenses/by-sa/4.0/）。</p>
      <nav class="wiki-toc" aria-label="維基百科分節">{toc}</nav>
{wiki}
    </section>
    <section class="life-section" id="shiji">
      <h2>史記·孔子世家</h2>
      <p class="source-note">漢司馬遷撰。文字錄自<a href="https://ctext.org/shiji/kong-zi-shi-jia/zh" target="_blank" rel="noopener">中國哲學書電子化計劃</a>，段次依原頁。</p>
{shiji}
    </section>
    <nav class="page-nav"><a class="nav-btn home" href="./">篇目</a></nav>"""
crumb = '<a href="./">論語</a><span class="sep">›</span><strong>孔子生平</strong>'
(ROOT / "kongzi.html").write_text(page("孔子生平 — 論語", None, crumb, body, FANLI_LINK, pinyin="data/kongzi-pinyin.json"), encoding="utf-8")

# 凡例
ITEMS = [
    ("底本", "以清代《武英殿十三經注疏》本《論語注疏》（三國魏何晏集解、北宋邢昺疏）為底本。文字錄自<a href=\"http://ctext.org/zh\">中國哲學書電子化計劃</a>，繁體，新式標點。原頁附有校記者，於該章原文下列出。"),
    ("篇章", "全書二十篇。首頁列篇目，每篇獨立成頁，列出該篇各章原文；點選一章，即進入該章，可逐章前後翻閱。各篇內容陸續收錄，尚未收錄者暫只列篇名。"),
    ("三項開關", "每章原文下設「現代文」「英譯」「注解」三個開關，預設收合，點按展開；換章後恢復收合。"),
    ("注解", "依次收錄南宋朱熹《四書章句集注》、何晏《論語集解》及邢昺《論語注疏》之疏文。朱注與何晏集解中所引原文加粗另起，以便對照；邢疏依原文照錄。原頁之校勘附註列於各家之末。朱熹分章間有與注疏本不同者，本站章次以注疏本為準。"),
    ("現代文", "譯者未署名，出自中國哲學書電子化計劃網站。本站改正其中明顯錯字與部分誤譯，故與原頁不盡相同。"),
    ("英譯", "採用理雅各（James Legge）譯本，見 <cite>The Chinese Classics</cite> 第一卷（一八六一年）。文中人名等拼寫採現代漢語拼音，與原刊本不盡相同。"),
    ("字下注音", "以《通用規範漢字表》一級字表（三千五百字）為界，原文與篇名中一級字以外之字，於字下標注漢語拼音；注解、現代文不另注音。頂部「注音」開關預設開啟，可隨時關閉。"),
    ("關於《論語》", "首頁另設「關於《論語》」一頁，節錄中文維基百科<a href=\"https://zh.wikipedia.org/zh-tw/%E8%AE%BA%E8%AF%AD\" target=\"_blank\" rel=\"noopener\">〈論語〉條目</a>序言及〈流傳〉、〈結構〉、〈著名注疏〉、〈考古發現〉各節，採繁體，移除資訊框、圖片與註腳，並校改個別文字。依 CC BY-SA 4.0 授權使用。"),
    ("孔子生平", "首頁另設「孔子生平」一頁，先列維基百科所述，次列《史記·孔子世家》。兩者說法有出入處，各依其舊，不作統一。"),
    ("孔子生平·維基百科", "節錄中文維基百科<a href=\"https://zh.wikipedia.org/zh-tw/%E5%AD%94%E5%AD%90\">〈孔子〉條目</a>序言及〈家世〉、〈生平〉、〈思想〉、〈教育〉、〈經學〉、〈文藝〉、〈宗教〉、〈個性為人〉、〈家庭〉、〈弟子〉、〈後裔〉、〈傳說〉、〈崇拜〉各節，採繁體，移除圖片與註腳，並校改個別文字。依 <a href=\"https://creativecommons.org/licenses/by-sa/4.0/deed.zh-hant\">CC BY-SA 4.0</a> 授權使用。"),
    ("孔子生平·史記", "漢司馬遷《史記·孔子世家》全文八十五段，錄自<a href=\"https://ctext.org/shiji/kong-zi-shi-jia/zh\">中國哲學書電子化計劃</a>。原文中非一級字亦於字下注音。"),
    ("閱讀", "頂部 <code>A-</code>、<code>A+</code> 可縮放原文字級。各篇、各章皆有獨立網址（如 <code>01.html#c1</code> 為〈學而〉第一章），可直接收藏或分享。"),
    ("題圖與圖標", "首頁題圖「論語」及網頁圖標，集字自唐代李陽冰《千字文》篆書，摹描字形並修整邊緣而成。"),
]
items = "\n".join(f"      <li><b>{k}。</b>{v}</li>" for k, v in ITEMS)
body = f"""    <header class="page-header"><p class="page-kicker">編輯體例說明</p><h1 class="page-title">凡例</h1></header>
    <ol class="fanli-list">
{items}
    </ol>"""
crumb = '<a href="./">論語</a><span class="sep">›</span><strong>凡例</strong>'
back = """
    <div class="topbar-controls"><a class="ctrl-btn" href="./">返回篇目</a></div>"""
(ROOT / "fanli.html").write_text(page("凡例 — 論語", None, crumb, body, '<a href="./">返回篇目</a>', back, False), encoding="utf-8")
