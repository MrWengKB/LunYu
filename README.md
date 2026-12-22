# 論語

《論語》繁體中文閱讀網站：主頁列二十篇，每篇獨立頁面列出該篇各章原文。
點開一章後有「注解」「現代文」「英譯」三個開關，預設關閉；《通用規範漢字表》一級字以外的字於字下標注漢語拼音。

網址：https://lunyu.mrwengkb.com

## 目前狀態

章節內容尚未收錄（底本來源待定）。

## 結構

- `data/analects.json`：各篇章節，每章格式為 `{"text": "原文", "notes": [], "modern": "", "english": ""}`
- `data/pinyin.json`：注音對照表（收錄章節後需依全文補齊）
- `tools/build_pages.py`：由資料生成 `index.html` 與 `01.html`–`20.html`
- `js/app.js`、`style.css`：章節顯示、開關與樣式
