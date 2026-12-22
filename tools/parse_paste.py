#!/usr/bin/env python3
"""將手動複製的篇章頁面文字轉為 data/analects.json 的章節。

用法：python3 tools/parse_paste.py 貼文.txt 篇序
只讀本機文字檔，不連網。
"""
import html
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data/analects.json"
HEAD = re.compile(r"^《(四書章句集注|論語注疏)·[^》]+》 #(\d+)\.(\d+)$")
SUP = "¹²³⁴⁵"


def bare(text):
    """回傳去標點後的字串及各字在原文的位置。"""
    pos = [i for i, ch in enumerate(text) if ch.isalnum() and ch not in SUP and not ch.isdigit()]
    return "".join(text[i] for i in pos).translate(str.maketrans("悌巳已尢灶太栢", "弟己己尤竈大柏")), pos


def split_quotes(body, original):
    """按原文各句在注文中依次定位，分成引文 q 與注語 n。"""
    flat, pos = bare(body)
    spans, start = [], 0
    for clause in re.split(r"[，。：；？！「」『』]+", original):
        key = bare(clause)[0]
        if not key:
            continue
        at = flat.find(key, start)
        if at < 0:
            print(f"  未定位：{clause}", file=sys.stderr)
            continue
        a, b = pos[at], pos[at + len(key) - 1] + 1
        while b < len(body) and body[b] in "，。：；？！」』" + SUP:
            b += 1
        while a > 0 and body[a - 1] in "「『":
            a -= 1
        lead = re.search(r"(子曰|有子曰|曾子曰|子夏曰|子貢曰|哀公問曰|孔子對曰|樊遲曰)：「?$", body[:a])
        if lead:
            a = lead.start()
        # 只相隔標點的引文併為一段
        if spans and not bare(body[spans[-1][1]:a])[0]:
            spans[-1][1] = b
        else:
            spans.append([a, b])
        start = at + len(key)
    parts, cur = [], 0
    for a, b in spans:
        if a > cur:
            parts.append(["n", body[cur:a]])
        parts.append(["q", body[a:b]])
        cur = b
    if cur < len(body):
        parts.append(["n", body[cur:]])
    return parts


def parse(raw):
    raw = html.unescape(raw).replace("\r", "").split("\nURN:")[0]
    blocks = re.split(r"^\d+ 打開字典[^\n]*\n", raw, flags=re.M)[1:]
    chapters = []
    for n, block in enumerate(blocks, 1):
        split = re.split(r"^[A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)+:\s*$", block, flags=re.M)
        head, english = split if len(split) == 2 else (block, "")
        if not english:
            print(f"第 {n} 章缺英譯", file=sys.stderr)
        lines = [l.strip() for l in head.split("\n") if l.strip()]
        foot = []
        # 最後一段：獨立的原文行，其後可能有校記
        while re.match(r"^\d\. ", lines[-1]):
            foot.insert(0, lines.pop())
        original = lines.pop()
        tail = english.strip().split("\n")
        while re.match(r"^\d\. ", tail[-1] if tail else ""):
            foot.append(tail.pop().strip())
        english = "\n".join(l for l in tail if l.strip())
        sections = []
        for line in lines:
            m = HEAD.match(line)
            if m:
                # 三家分章偶有不同（公冶長首兩章朱注合一；子罕末兩章注疏合一），
                # 注疏編號須等於本章，或比本章少一
                assert m[1] == "四書章句集注" or int(m[2]) in (n, n - 1), (n, line)
                source = "朱熹《四書章句集注》" if m[1] == "四書章句集注" else (
                    "《論語注疏》何晏集解" if m[3] == "1" else "《論語注疏》邢昺疏")
                sections.append({"source": source, "body": "", "notes": []})
            elif re.match(r"^\d\. ", line):
                sections[-1]["notes"].append(line)
            else:
                sections[-1]["body"] += line
        # 頁面偶將下一章的朱注一併展開：同章有兩段朱注時，只留引及本章原文者
        head = bare(original)[0][:4]
        if sum(s["source"].startswith("朱熹") for s in sections) > 1:
            sections = [s for s in sections if not s["source"].startswith("朱熹") or head in bare(s["body"])[0]]
        notes = []
        for s in sections:
            body = re.sub(r"」1千乘", "」¹千乘", s["body"])
            if s["source"].endswith("邢昺疏"):
                parts = [["n", body]]
            else:
                print(f"第 {n} 章 {s['source']}", file=sys.stderr)
                parts = split_quotes(body, original.translate(str.maketrans("", "", SUP)))
            entry = {"source": s["source"], "parts": parts}
            if s["notes"]:
                entry["footnotes"] = s["notes"]
            notes.append(entry)
        chapter = {"text": original.translate(str.maketrans("", "", SUP)), "notes": notes,
                   "modern": "", "english": english.strip()}
        if foot:
            chapter["textFootnotes"] = foot
        chapters.append(chapter)
    return chapters


if __name__ == "__main__":
    chapters = parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
    data = json.loads(DATA.read_text(encoding="utf-8"))
    data["books"][int(sys.argv[2]) - 1]["chapters"] = chapters
    rows = ",\n".join("    " + json.dumps(b, ensure_ascii=False, separators=(",", ":")) for b in data["books"])
    DATA.write_text('{\n  "books": [\n' + rows + "\n  ]\n}\n", encoding="utf-8")
    print(len(chapters), "章")
