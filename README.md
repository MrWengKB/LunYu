# 論語

《論語》繁體中文閱讀網站：主頁列二十篇，每篇獨立頁面列出該篇各章原文。
點開一章後有「現代文」「英譯」「注解」三個開關，預設關閉；《通用規範漢字表》一級字以外的字於字下標注漢語拼音。

網址：https://lunyu.mrwengkb.com

## 目前狀態

已收錄〈學而〉十六章、〈為政〉二十四章、〈八佾〉二十六章、〈里仁〉二十六章、〈公冶長〉二十八章、〈雍也〉三十章、〈述而〉三十八章、〈泰伯〉二十一章、〈子罕〉三十一章、〈鄉黨〉十八章、〈先進〉二十六章、〈顏淵〉二十四章、〈子路〉三十章、〈憲問〉四十四章、〈衛靈公〉四十二章、〈季氏〉十四章、〈陽貨〉二十六章、〈微子〉十一章、〈子張〉二十五章、〈堯曰〉三章，二十篇全部收齊。文字由手動複製的頁面整理，不以程式抓取 ctext.org。

## 結構

- `data/analects.json`：各篇章節，每章含 `text`、`notes`（出處與引文／注語分段）、`modern`、`english`
- `img/title.svg`、`img/title.png`、`favicon.svg/png/ico`：題圖與圖示，描自李陽冰《千字文》集字
- `data/pinyin.json`：注音對照表（收錄章節後需依全文補齊）
- `tools/parse_paste.py`：將複製的頁面文字轉入資料檔
- `tools/add_modern.py`：填入現代漢語譯文
- `tools/build_pages.py`：由資料生成 `index.html`、`01.html`–`20.html` 與凡例頁 `fanli.html`
- `data/about.json`：「關於《論語》」頁（`about.html`）的維基百科節錄
- `data/kongzi.json`、`data/kongzi-pinyin.json`：「孔子生平」頁（`kongzi.html`）的維基百科節錄、《史記·孔子世家》全文與注音
- `js/app.js`、`style.css`：章節顯示、開關與樣式
