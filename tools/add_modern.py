#!/usr/bin/env python3
"""將手動複製的「現代漢語」頁面文字填入 data/analects.json 的 modern 欄。

用法：python3 tools/add_modern.py 貼文.txt 篇序
只讀本機文字檔，不連網。各章原文須與資料檔一致才會寫入。
"""
import html
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data/analects.json"


def key(text):
    return "".join(ch for ch in text if "\u3400" <= ch <= "\u9fff")


raw = html.unescape(Path(sys.argv[1]).read_text(encoding="utf-8")).replace("\r", "")
data = json.loads(DATA.read_text(encoding="utf-8"))
chapters = data["books"][int(sys.argv[2]) - 1]["chapters"]
blocks = re.split(r"^\d+ 打開字典", raw, flags=re.M)[1:]
assert len(blocks) == len(chapters), (len(blocks), len(chapters))
for n, (block, chapter) in enumerate(zip(blocks, chapters), 1):
    # 去掉欄目名（如「公冶長:」）與功能列，餘下依次為原文、現代文
    cells = [l.split("\t")[-1].strip() for l in block.split("\n")]
    original, modern = [c for c in cells if c and not c.endswith((":", "更多訊息"))][:2]
    assert key(original) == key(chapter["text"]), f"第 {n} 章原文不符"
    # 現代文統一用標準繁體
    chapter["modern"] = modern.translate(str.maketrans("衹麽衆", "只麼眾"))
rows = ",\n".join("    " + json.dumps(b, ensure_ascii=False, separators=(",", ":")) for b in data["books"])
DATA.write_text('{\n  "books": [\n' + rows + "\n  ]\n}\n", encoding="utf-8")
print(len(chapters), "章")
