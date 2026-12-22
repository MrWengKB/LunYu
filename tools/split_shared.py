#!/usr/bin/env python3
"""相鄰數章共用同一段注時（原書合為一章），按各章起句分開。

用法：python3 tools/split_shared.py 篇序
在 parse_paste.py 之後執行。跨兩章的總論隨後一章。
"""
import json
import re
import sys

from parse_paste import DATA, SUP, bare


def cut_at(body, chapter_text):
    """回傳注文中下一章起句的位置（含其前的引號）。"""
    # 「子曰」之類不能用來定位，取其後第一句
    first = next(k for k in (bare(c)[0] for c in re.split(r"[，。：；？！「」『』]+", chapter_text))
                 if k and k not in ("子曰", "曰", "孔子曰", "曾子曰"))
    flat, pos = bare(body)
    at = flat.find(first)
    assert at > 0, (first, body[:30])
    i = pos[at]
    while i > 0 and body[i - 1] in "「『":
        i -= 1
    lead = re.search(r"「?(?:子曰|曾子曰|孔子曰)：[「『]?$", body[:i])
    return lead.start() if lead else i


def slice_parts(parts, a, b):
    out, start = [], 0
    for kind, text in parts:
        piece = text[max(a - start, 0):max(b - start, 0)]
        if piece:
            out.append([kind, piece])
        start += len(text)
    return out


def split_book(chapters):
    sources = {n["source"] for c in chapters for n in c["notes"]}
    for source in sorted(sources):
        def note(i):
            return next((n for n in chapters[i]["notes"] if n["source"] == source), None)

        def body(i):
            n = note(i)
            return "".join(p[1] for p in n["parts"]) if n else None

        i = 0
        while i < len(chapters):
            j, whole = i + 1, body(i)
            while whole and j < len(chapters) and body(j) == whole:
                j += 1
            if j - i > 1:
                parts, feet = note(i)["parts"], note(i).get("footnotes", [])
                cuts = [0] + [cut_at(whole, chapters[k]["text"]) for k in range(i + 1, j)] + [len(whole)]
                assert cuts == sorted(set(cuts)), cuts
                for k, a, b in zip(range(i, j), cuts, cuts[1:]):
                    n = note(k)
                    n["parts"] = slice_parts(parts, a, b)
                    mine = [f for f in feet if SUP[int(f.split(".")[0]) - 1] in whole[a:b]]
                    n.pop("footnotes", None)
                    if mine:
                        n["footnotes"] = mine
                    print(f"第 {k + 1} 章 {source}：{whole[a:b][:16]}…{whole[a:b][-16:]}")
            i = j


if __name__ == "__main__":
    data = json.loads(DATA.read_text(encoding="utf-8"))
    split_book(data["books"][int(sys.argv[1]) - 1]["chapters"])
    rows = ",\n".join("    " + json.dumps(b, ensure_ascii=False, separators=(",", ":")) for b in data["books"])
    DATA.write_text('{\n  "books": [\n' + rows + "\n  ]\n}\n", encoding="utf-8")
