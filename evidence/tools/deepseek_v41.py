"""DeepSeek-V4.1-Flash-1214 中文默认输出的口癖统计。

用法：
    python3 -I evidence/tools/deepseek_v41.py fetch /tmp/ds41.json     # 联网，只取中文行，不下载整包
    python3 -I evidence/tools/deepseek_v41.py report /tmp/ds41.json [deepseek-qa-triples.jsonl]

数据：Hugging Face brandonmusic/DeepSeek-V4.1-Flash-1214-OnPolicy-T1-Rollouts（混合许可，原文不入库）。
对照（可选）：shi-YangYang/remove-ai-feel 仓库 tests/fixtures/corpus/external/cred/ 下的 C-ReD 子集，取 human_answer。
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = "brandonmusic/DeepSeek-V4.1-Flash-1214-OnPolicy-T1-Rollouts"
HAN = re.compile(r"[一-鿿]")
BOLD = re.compile(r"\*\*([^*\n]+)\*\*")


def han(s):
    return len(HAN.findall(s))


def page(args):
    split, offset = args
    q = urllib.parse.urlencode(dict(dataset=REPO, config="default", split=split, offset=offset, length=100,
                                    where="\"response_text\" LIKE '%的%是%'"))
    for attempt in range(4):  # 这个接口偶尔返回 503
        try:
            with urllib.request.urlopen(f"https://datasets-server.huggingface.co/filter?{q}", timeout=40) as r:
                return [x["row"] for x in json.load(r)["rows"]]
        except (urllib.error.URLError, TimeoutError):
            if attempt == 3:
                raise
            time.sleep(3)


def fetch(out):
    jobs = [("train", o) for o in range(0, 700, 100)] + [("reasoning_8k", 0)]
    rows, seen = [], set()
    with ThreadPoolExecutor(4) as ex:
        for batch in ex.map(page, jobs):
            for r in batch:
                t = (r["response_text"] or "").replace("<｜end▁of▁sentence｜>", "").strip()
                t = re.sub(r"```.*?```", "", t, flags=re.S)
                if han(t) < 30 or han(t) < 0.3 * len(t) or t in seen:
                    continue
                seen.add(t)
                rows.append(dict(domain=r["domain"], multi="<｜Assistant｜>" in r["prompt_text"][:-20], t=t))
    Path(out).write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    print(len(rows), "篇")


def last(t):
    return [x for x in t.split("\n") if x.strip()][-1]


def longbold(t, n):
    return any(han(x) >= n for x in BOLD.findall(t))


FEATURES = {
    "加粗": lambda t: BOLD.search(t),
    "整句加粗（≥12 字）": lambda t: longbold(t, 12),
    "最后一段加粗收尾（≥10 字）": lambda t: longbold(last(t), 10),
    "标题": lambda t: re.search(r"(?m)^#{1,6} ", t),
    "一句话总结": lambda t: re.search(r"一句话(总结|概括|收束|记忆|核心|定义)|(总结|归纳)[^\n]{0,6}一句话|所以一句话|(最终|核心)[^\n]{0,5}一句话|一句话：", t),
    "开头先判定对方": lambda t: re.match(r"[#*> ]*(对[，,。]|是[，,。]|你说得|您说得|完全正确|你的(归纳|总结|直觉|理解|判断|追问|问题|观察|思路|分析)[^。\n]{0,8}(对|准确|到位|正确|关键|好)|可以[，,*]|需要[，,])", t),
    "不是 A，而是 / 是 B": lambda t: re.search(r"不是[^。！？\n]{1,25}[，。、—]+\s*(而是|是)", t),
    "箭头": lambda t: "→" in t,
    "斜杠并列": lambda t: re.search(r"[一-鿿]/[一-鿿]", t),
    "≥5 个带引号的短词": lambda t: len(re.findall(r"[“「\"][^”」\"\n]{2,8}[”」\"]", t)) >= 5,
}


def report(path, human=None):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    g = {"单轮问答": [r["t"] for r in rows if r["domain"] == "chat" and not r["multi"]],
         "多轮问答": [r["t"] for r in rows if r["domain"] == "chat" and r["multi"]],
         "带格式约束": [r["t"] for r in rows if r["domain"] == "rl_mixed"]}
    if human:
        g["人类"] = [json.loads(l)["human_answer"] for l in Path(human).read_text(encoding="utf-8").splitlines() if l.strip()]
    for k, v in g.items():
        print(k, len(v), "篇", sum(map(han, v)), "字")
    print("\n特征\t" + "\t".join(g))
    for name, f in FEATURES.items():
        print(name + "\t" + "\t".join(f"{100 * sum(bool(f(t)) for t in v) / len(v):.0f}%" for v in g.values()))
    pats = json.loads((Path(__file__).resolve().parents[2] / "scripts/patterns.json").read_text(encoding="utf-8"))["deepseek"]
    print("\n扫描规则命中篇数")
    for p in pats:
        print(p["id"], p["hint"], [sum(bool(re.search(p["re"], t, re.M)) for t in v) for v in g.values()])


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("fetch", "report"):
        sys.exit(__doc__)
    fetch(sys.argv[2]) if sys.argv[1] == "fetch" else report(*sys.argv[2:4])
