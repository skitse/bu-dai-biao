"""标题 / 强调句里的祈使、先后、「把」统计。

用法：
    python3 -I evidence/tools/ba_construction.py extract /tmp/ba.json
    python3 -I evidence/tools/headline_imperative.py /tmp/ba.json [人写标题.csv]

只数「成句的大字」：带逗号或空格、不少于 8 个汉字。
位置：界面/幻灯片文件里的 h1–h3、strong/b/em、blockquote、class 含 title/slogan/caption 等的元素、
title:/标题: 这类字段；以及对话回复里加粗的句子。
人写标题.csv 需要有「标题」一列。
"""
import collections
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ba_construction as b

TAGS = re.compile(r"<(h[1-3]|strong|b|em|mark|blockquote|figcaption)\b[^>]*>(.*?)</\1>", re.S)
CLS = re.compile(r"<(\w+)[^>]*class(?:Name)?=\"[^\"]*(?:title|headline|slogan|tagline|caption|kicker|lead|quote|punch|big|hero|takeaway|conclusion)[^\"]*\"[^>]*>(.*?)</\1>", re.S | re.I)
KV = re.compile(r"""(?:\b(?:title|headline|subtitle|heading|slogan|tagline|takeaway|punch|kicker|caption|conclusion)|标题|金句|结论|副标题|强调)["']?\s*[:=]\s*["']([^"'\n]{4,60})["']""", re.I)
MD = re.compile(r"^#{1,3}\s+(.+)$", re.M)
BOLD = re.compile(r"\*\*([^*\n]{6,60})\*\*")
VERB = "别|不要|请|先|让|把|用|从|按|给|拿|带|去|停|想(?!起)|问|找|盯|守|抓|记住|试|打开|选|看|写|做|留|放|交给|告别|拒绝|开始|停止|学会|少|多|只|一次只|慢慢|认真|大胆|直接|立刻|马上"
F = {
    "祈使起头": re.compile(rf"^(?:{VERB})(?!于|户|法|意|途|来)"),
    "先…再 / ，再": re.compile(r"先[^，。]{1,14}[，,、 ]?\s*(?:再|然后|才)|[，,]\s*再"),
    "把": b.BA,
}


def clean_head(s):
    s = re.sub(r"<br\s*/?>", "，", s)
    s = re.sub(r"<[^>]+>|\{[^}]*\}", "", s).strip(" \n\t。！*#·|")
    return re.sub(r"^[\d一二三四五六七八九十]+[\.、）)]\s*", "", s)


def sentence_like(s):
    return 8 <= b.han(s) <= 40 and re.search(r"[，, ]", s) and not re.search(r"[=;$\\\n]", s)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    d = json.load(open(sys.argv[1]))
    corp = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in d["files"]:
        g, k = b.group(r["m"]), b.kind(r)
        if not g or not k or (b.BAD.search(r["p"]) and not re.search("deck|slide", r["p"], re.I)):
            continue
        t = r["t"]
        found = [m.group(2) for m in TAGS.finditer(t)] + [m.group(2) for m in CLS.finditer(t)] + KV.findall(t)
        if k == "ppt":
            found += MD.findall(t)
        corp["文件里的标题和强调"][g] |= {clean_head(s) for s in found}
    for name, ts in d["chat"].items():
        g = b.group(name)
        if g:
            for t in ts:
                corp["对话里的加粗句"][g] |= {s.strip(" 。") for s in BOLD.findall(b.clean(t))}
    if len(sys.argv) > 2:
        with open(sys.argv[2], encoding="utf-8-sig") as fh:
            corp["人写标题"]["人写"] = {r["标题"] for r in csv.DictReader(fh) if r.get("标题")}
    for name, groups in corp.items():
        print(f"\n## {name}\n\n| 来源 | 句 | " + " | ".join(F) + " | 三者任一 |")
        for g, v in groups.items():
            s = [x for x in v if sentence_like(x)]
            if not s:
                continue
            cells = [f"{sum(1 for x in s if p.search(x)) / len(s) * 100:.0f}%" for p in F.values()]
            a = sum(1 for x in s if any(p.search(x) for p in F.values()))
            print(f"| {g} | {len(s)} | " + " | ".join(cells) + f" | {a / len(s) * 100:.0f}% |")


if __name__ == "__main__":
    main()
