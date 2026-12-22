(() => {
  const TOGGLES = [
    { key: "modern", label: "現代文" },
    { key: "english", label: "英譯" },
    { key: "notes", label: "注解" },
  ];
  const bookId = Number(document.body.dataset.book || 0);
  const pinyinBtn = document.getElementById("pinyinBtn");
  let pinyin = {};
  let chapters = [];
  let showPinyin = true;
  let fontScale = 1.98;

  const esc = (s) => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

  const ruby = (text) =>
    Array.from(text, (ch) =>
      showPinyin && pinyin[ch] ? `<ruby>${esc(ch)}<rp>(</rp><rt>${esc(pinyin[ch])}</rt><rp>)</rp></ruby>` : esc(ch)
    ).join("");

  // 篇名等靜態文字的注音
  function annotate() {
    for (const el of document.querySelectorAll(".py")) {
      if (!el.dataset.raw) el.dataset.raw = el.textContent;
      el.innerHTML = ruby(el.dataset.raw);
    }
  }

  const footnotes = (list, label = "") =>
    (list || []).map((f) => `<p class="footnote">${label}${esc(f)}</p>`).join("");

  // 注文中引錄的原文（q）另起一段並加粗，其後接注語（n）
  function commentary(note) {
    const groups = [];
    for (const [kind, text] of note.parts) {
      if (kind === "q" || !groups.length) groups.push("");
      groups[groups.length - 1] +=
        kind === "q"
          ? `<strong class="quote">${esc(text)}</strong>`
          : esc(text).replace(/(?!^)(?=○(正義曰|注)|【疏】)/g, "</p><p>");
    }
    const body = groups.map((g) => `<p>${g}</p>`).join("");
    return `<section class="commentary"><h2>${esc(note.source)}</h2>${body}${footnotes(note.footnotes)}</section>`;
  }

  function panelContent(key, c) {
    if (key === "notes") return (c.notes || []).map(commentary).join("") || "<p>（未收錄）</p>";
    if (key === "modern") return c.modern ? `<p>${esc(c.modern)}</p>` : "<p>現代文尚未提供。</p>";
    return c.english ? `<p>${esc(c.english)}</p>` : '<p lang="zh-Hant">（未收錄）</p>';
  }

  // 網址無 #cN 時列出全篇各章（僅原文）；#cN 顯示該章及三個開關
  function renderChapters() {
    const box = document.getElementById("chapters");
    if (!chapters.length) {
      box.innerHTML = `<p class="empty">本篇章節尚未收錄。</p>`;
      return;
    }
    const n = Number((location.hash.match(/^#c(\d+)$/) || [])[1] || 0);
    const c = chapters[n - 1];
    if (!c) {
      box.innerHTML = chapters
        .map((ch, i) => `<a class="chapter-item" href="#c${i + 1}"><span class="chapter-num">第 ${i + 1} 章</span><p class="chapter-text py">${esc(ch.text)}</p></a>`)
        .join("");
      annotate();
      return;
    }
    const buttons = TOGGLES.map(
      (t) => `<button type="button" class="toggle-btn ${t.key}" aria-expanded="false" aria-controls="p-${t.key}"><span>${t.label}</span><span class="caret">▸</span></button>`
    ).join("");
    const panels = TOGGLES.map((t) => {
      const lang = t.key === "english" ? ' lang="en"' : "";
      return `<div class="panel ${t.key}" id="p-${t.key}"${lang} hidden>${panelContent(t.key, c)}</div>`;
    }).join("");
    const step = (m, label, cls) =>
      chapters[m - 1] ? `<a class="nav-btn ${cls}" href="#c${m}">${label}</a>` : `<span class="nav-btn ${cls} disabled">${label}</span>`;
    box.innerHTML = `<article class="chapter"><span class="chapter-num">第 ${n} 章</span><p class="chapter-text py">${esc(c.text)}</p>${footnotes(c.textFootnotes, "校記：")}<div class="toggle-row">${buttons}</div>${panels}</article><nav class="page-nav chapter-nav" aria-label="上下章">${step(n - 1, "← 上一章", "prev")}<a class="nav-btn home" href="#">本篇各章</a>${step(n + 1, "下一章 →", "next")}</nav>`;
    annotate();
  }

  window.addEventListener("hashchange", () => {
    if (!chapters.length) return;
    renderChapters();
    window.scrollTo(0, 0);
  });

  document.addEventListener("click", (e) => {
    const btn = e.target.closest(".toggle-btn");
    if (!btn) return;
    const open = btn.getAttribute("aria-expanded") !== "true";
    btn.setAttribute("aria-expanded", String(open));
    document.getElementById(btn.getAttribute("aria-controls")).hidden = !open;
  });

  pinyinBtn.addEventListener("click", () => {
    showPinyin = !showPinyin;
    pinyinBtn.classList.toggle("active", showPinyin);
    pinyinBtn.setAttribute("aria-pressed", String(showPinyin));
    annotate();
  });

  function scale(delta) {
    fontScale = Math.min(3, Math.max(1.5, fontScale + delta));
    document.documentElement.style.setProperty("--text-size", fontScale.toFixed(2) + "rem");
  }
  document.getElementById("fontDownBtn").addEventListener("click", () => scale(-0.18));
  document.getElementById("fontUpBtn").addEventListener("click", () => scale(0.18));

  async function init() {
    try {
      const get = async (url) => {
        const res = await fetch(url);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      };
      pinyin = await get(document.body.dataset.pinyin || "data/pinyin.json");
      if (bookId) {
        const data = await get("data/analects.json");
        chapters = data.books.find((b) => b.id === bookId).chapters;
        renderChapters();
      }
      annotate();
    } catch (err) {
      const box = document.getElementById("chapters");
      if (box) box.innerHTML = `<p class="empty">載入資料失敗：${esc(err.message)}</p>`;
    }
  }
  init();
})();
