"""「把」字句统计：agent 对话 vs 界面 / 幻灯片文案。

用法：
    python3 -I evidence/tools/ba_construction.py extract /tmp/ba.json
    python3 -I evidence/tools/ba_construction.py report /tmp/ba.json [hc3.json]

extract 读本机 ~/.claude/projects、~/.codex/sessions（含 .zst）、~/.dsh/sessions（.zstd），
需要 zstd 命令。输出三部分：
  chat  模型写给用户的中文消息（不含工具输出、思维链）
  files 模型通过 Write / Edit / apply_patch / heredoc 写进文件的内容，带目标路径
  user  用户自己打的中文指令（≤300 汉字，去掉系统注入和子代理提示）
hc3.json 可选：Hello-SimpleAI/HC3-Chinese 的若干行（字段 human_answers、chatgpt_answers），
用 datasets-server 的 /rows 接口取。
原始文本含个人项目内容，不要提交。
"""
import collections
import glob
import json
import os
import re
import subprocess
import sys

HAN = re.compile(r"[一-鿿]")
BA_P = r"(?<![一两几火拖车个这那把])把(?![握关手戏柄脉守控玩门头式持酒盏兄子把])"
BA = re.compile(BA_P)
X = r"[^，。；！？\n]{1,25}?"
TYPES = {
    "A 把X改成/换成/拆成Y": BA_P + X + r"(改|换|拆|写|做|变|合|设|当|归|整理|转|调|压|缩|翻译|分|拼|理|练|说|养|化)(成|为)",
    "B 把X放进/挪到/并进Y": BA_P + X + r"(放|并|加|写|挪|移|塞|装|接|合并|丢|扔|搬|填|收|贴|带|推|同步|复制|拷|传|存|留|落)(进|到|入|回|在)",
    "C 我会把/先把/我把": r"(我会|我先|先|我|我已经|我已|我来|我去|我再|再)" + BA_P,
    "D 把X做好/处理掉/讲清楚": BA_P + X + r"(做|弄|处理|搞|理|收|补|改|修|删|去|清|讲|说|写|跑|核|对|看)(好|完|掉|干净|清楚|明白|全|齐|通|上|一遍)",
    "F 把X进行/加以": BA_P + X + r"(进行|加以|予以|作出)",
    "G 把X变成/还给/带回(标语)": BA_P + r"[^，。]{0,20}?[，,]?[^，。]{0,6}?(变成|还给|交给|留给|带回|带到|接回|落到|变得)",
    "H 把X，V成Y(逗号断开)": BA_P + r"[^，。,；\n成到进回给]{2,18}[，,][^，。；\n]{0,8}?(成|到|进|回|给|还给|交给|留给)",
}
TYPES = {k: re.compile(v) for k, v in TYPES.items()}
TAG = re.compile(r"把[^，。]{0,20}?[，,]?[^，。]{0,6}?(变成|变得|还给|交给|留给|带到|带回|带进|留在|留下|变|化成|说成|练成|养成|做成|打磨|理成|接回|落到|变清楚)")


def han(s):
    return len(HAN.findall(s))


def lines(f):
    if f.endswith((".zst", ".zstd")):
        out = subprocess.run(["zstd", "-dc", f], capture_output=True).stdout
        return out.decode("utf-8", "ignore").splitlines()
    return open(f, errors="ignore")


def group(m):
    m = m.lower()
    if "deepseek" in m: return "DeepSeek V4/V4.1 Flash"
    if "opus-5-5" in m or "opus-5.5" in m: return "Claude Opus 5.5"
    if "sonnet-5-5" in m: return "Claude Sonnet 5.5"
    if "haiku-5-5" in m: return "Claude Haiku 5.5"
    if "fable" in m: return "Claude Fable 5.2"
    if "gpt-6.2" in m: return "GPT-6.2"
    if "gpt-6.1" in m: return "GPT-6.1"
    if "gpt-6-" in m: return "GPT-6"
    if re.search(r"gpt-5\.[456]", m): return "GPT-5.4–5.6"
    return None


# ---------- extract ----------
PATCH = re.compile(r"\*\*\* (?:Add|Update) File: ([^\n\\]+)")
HERE = re.compile(r"cat\s*>>?\s*['\"]?([^\s'\"<]+)['\"]?\s*<<-?\s*['\"]?(\w+)['\"]?\n(.*?)\n\2", re.S)


def extract(out_path):
    chat = collections.defaultdict(list)
    files = []
    user = set()

    def add(model, path, text, src):
        if isinstance(text, list): text = "\n".join(map(str, text))
        if isinstance(text, str) and HAN.search(text):
            files.append(dict(m=model, p=path or "", t=text, s=src))

    def blob(model, s, src):
        if "*** Begin Patch" in s:
            i = s.find("*** Begin Patch")
            if "\n" not in s[i:i + 200] and "\\n" in s:
                s = s.replace("\\n", "\n").replace('\\"', '"')
            for part in re.split(r"(?=\*\*\* (?:Add|Update|Delete) File: )", s):
                m = PATCH.match(part)
                if m:
                    plus = "\n".join(l[1:] for l in part.split("\n") if l.startswith("+") and not l.startswith("+++"))
                    add(model, m.group(1).strip(), plus, src + ":patch")
        for m in HERE.finditer(s):
            add(model, m.group(1), m.group(3), src + ":heredoc")
        if "write_text(" in s or ".write(" in s:
            add(model, "<script-write>", s, src + ":pywrite")

    for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"), recursive=True):
        sub = "/subagents/" in f
        for l in open(f, errors="ignore"):
            try: d = json.loads(l)
            except Exception: continue
            m = d.get("message") or {}
            if d.get("type") == "assistant":
                model = "cc:" + str(m.get("model"))
                c = m.get("content")
                if isinstance(c, list):
                    t = "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                    if han(t) > 20: chat[model].append(t)
                    for x in c:
                        if not (isinstance(x, dict) and x.get("type") == "tool_use"): continue
                        n, i = x.get("name", ""), x.get("input") or {}
                        if not isinstance(i, dict): continue
                        if n == "Write": add(model, i.get("file_path"), i.get("content"), "Write")
                        elif n == "Edit": add(model, i.get("file_path"), i.get("new_string"), "Edit")
                        elif n == "Bash": blob(model, i.get("command", ""), "Bash")
                        elif "publish_version" in n or n == "Artifact": add(model, "artifact.html", i.get("content"), "artifact")
                        elif "write_file" in n or "create_artifact" in n: add(model, i.get("path") or "od.html", i.get("content"), "od")
            elif d.get("type") == "user" and not sub and not d.get("isMeta") and not d.get("isSidechain"):
                c = m.get("content")
                if isinstance(c, list): c = "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                if isinstance(c, str):
                    c = c.strip()
                    if c.startswith("<") or "session that started" in c or "Caveat:" in c or "pasted_content" in c: continue
                    if 5 <= han(c) <= 300: user.add(c)

    cfiles = []
    for base in ["~/.codex/sessions", "~/.codex/archived_sessions"]:
        for ext in ["jsonl", "jsonl.zst"]:
            cfiles += glob.glob(os.path.expanduser(f"{base}/**/*.{ext}"), recursive=True)
    for f in cfiles:
        model = "codex-unknown"
        for l in lines(f):
            try: d = json.loads(l)
            except Exception: continue
            p = d.get("payload") or {}
            if not isinstance(p, dict): continue
            if d.get("type") == "turn_context" and p.get("model"): model = "codex:" + p["model"]
            if d.get("type") != "response_item": continue
            if p.get("type") == "message" and p.get("role") == "assistant":
                t = "".join(c.get("text", "") for c in p.get("content", []) if isinstance(c, dict))
                if han(t) > 20: chat[model].append(t)
            elif p.get("type") in ("function_call", "custom_tool_call"):
                a = p.get("arguments") or p.get("input") or ""
                if isinstance(a, str) and a.startswith("{"):
                    try:
                        j = json.loads(a)
                        if isinstance(j, dict): a = "\n".join(str(v) for v in j.values())
                    except Exception: pass
                blob(model, a if isinstance(a, str) else json.dumps(a, ensure_ascii=False), "codex")

    for f in glob.glob(os.path.expanduser("~/.dsh/sessions/**/*.zstd"), recursive=True):
        model = "dsh:?"
        for l in lines(f):
            try: d = json.loads(l)
            except Exception: continue
            t, data = d.get("type"), d.get("data") or {}
            if t == "model/selection": model = "dsh:" + str(data.get("model"))
            elif t == "assistant/message":
                msg = data.get("message", {})
                src = msg.get("source", {}) or {}
                txt = "".join(c.get("text", "") for c in msg.get("content", []) if isinstance(c, dict) and c.get("type") == "text")
                if han(txt) > 20: chat["dsh:" + str(src.get("model"))].append(txt)
            elif t == "user/message" and (data.get("source") or {}).get("kind") == "user":
                txt = "".join(c.get("text", "") for c in data.get("content", []) if isinstance(c, dict))
                if 5 <= han(txt) <= 300: user.add(txt)
            elif t == "tool/call":
                args = data.get("args") or data.get("input") or data.get("arguments") or {}
                if isinstance(args, str):
                    try: args = json.loads(args)
                    except Exception: args = {}
                if isinstance(args, dict) and ("content" in args or "new_string" in args):
                    add(model, args.get("path") or args.get("file_path"), args.get("content") or args.get("new_string"), "dsh")
                elif isinstance(args, dict):
                    blob(model, "\n".join(str(v) for v in args.values()), "dsh")

    json.dump(dict(chat=chat, files=files, user=sorted(user)), open(out_path, "w"), ensure_ascii=False)
    print("chat", {k: len(v) for k, v in chat.items()}, "\nfiles", len(files), "user", len(user))


# ---------- report ----------
UI_EXT = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".swift", ".dart", ".kt", ".astro"}
COMMENT = re.compile(r"^\s*(//|#|/\*|\*|<!--|--)")
SEG = re.compile(r"[^\"'`<>{}\n\[\]=]+")
BAD = re.compile(r"prompt|instruction|test|spec|agent|scenario|fixture|sample|mock|记录|底稿|核验|script-write|\.md$", re.I)
LLM = re.compile(r"用户|模型|不要|请|你必须|JSON|update|append|Canvas|草稿状态")


def kind(r):
    p, t = r["p"].lower(), r["t"]
    e = os.path.splitext(p)[1]
    if "ppt" in p or "slide" in p or "deck" in p or "pptx" in t or "pptxgen" in t or "marp:" in t: return "ppt"
    if e in UI_EXT or p in ("artifact.html", "od.html"): return "ui"
    if e in (".js", ".ts", ".mjs") and re.search(r"className=|<div|innerHTML|document\.|React|jsx", t): return "ui"
    return None


def sents(t):
    for s in re.split(r"[。！？!?\n；;]", t):
        s = s.strip(" -*#>|")
        if 6 <= han(s) <= 40: yield s


def clean(t):
    t = re.sub(r"```.*?```", "", t, flags=re.S)
    return re.sub(r"`[^`]*`", "", t)


def report(path, hc3=None):
    d = json.load(open(path))
    corp = collections.defaultdict(set)
    for k, v in d["chat"].items():
        g = group(k)
        if g: corp[g] |= {clean(t) for t in v}
    corp["人写·用户指令"] = set(d["user"])
    if hc3:
        rows = json.load(open(hc3))
        corp["人写·HC3"] = {a for r in rows for a in (r["human_answers"] or []) if isinstance(a, str)}
        corp["ChatGPT-3.5·HC3"] = {a for r in rows for a in (r["chatgpt_answers"] or []) if isinstance(a, str)}

    print("## 对话（次 / 10 万汉字）\n")
    print("| 来源 | 汉字 | 把 | " + " | ".join(TYPES) + " | 一句≥2个把 |")
    for g, ts in corp.items():
        N = sum(han(t) for t in ts) or 1
        cells = ["%.0f" % (sum(len(p.findall(t)) for t in ts) / N * 1e5) for p in TYPES.values()]
        multi = sum(1 for t in ts for s in re.split(r"[。！？!?\n；;]", t) if len(BA.findall(s)) >= 2)
        tot = sum(len(BA.findall(t)) for t in ts)
        print(f"| {g} | {N/1e4:.1f} 万 | {tot/N*1e5:.0f} | " + " | ".join(cells) + f" | {multi/N*1e5:.0f} |")

    copy = collections.defaultdict(dict)
    for r in d["files"]:
        g, c = group(r["m"]), kind(r)
        if not g or not c: continue
        if BAD.search(r["p"]) and not re.search(r"deck|slide", r["p"], re.I): continue
        for line in r["t"].split("\n"):
            if COMMENT.match(line): continue
            for seg in SEG.findall(line):
                if han(seg) >= 2 and not LLM.search(seg):
                    for s in sents(seg.strip()): copy[g][s] = r["p"]
    print("\n## 界面和幻灯片文案（6–40 字的句子，去重）\n")
    print("| 模型 | 句子 | 汉字 | 带把的句子 | 标语式把 | 标语式把 / 10 万字 |")
    for g, items in copy.items():
        N = sum(han(s) for s in items) or 1
        b = sum(1 for s in items if BA.search(s)); t = sum(1 for s in items if TAG.search(s))
        print(f"| {g} | {len(items)} | {N} | {b/len(items)*100:.1f}% | {t} | {t/N*1e5:.0f} |")

    H = re.compile(r"<h([1-4])[^>]*>(.*?)</h\1>\s*(?:<[^>]+>\s*){0,3}<(p|div|span)[^>]*>([^<]{4,80})<", re.S)
    SW = re.compile(r'Text\("([^"]{2,30})"\)[^\n]*\n(?:[^\n]*\n){0,4}?\s*Text\("([^"]{4,80})"\)')
    pairs = collections.defaultdict(set)
    for r in d["files"]:
        g = group(r["m"])
        if not g: continue
        for m in H.finditer(r["t"]):
            a, b = re.sub("<[^>]+>", "", m.group(2)).strip(), m.group(4).strip()
            if HAN.search(a + b): pairs[g].add((a, b))
        for m in SW.finditer(r["t"]):
            if HAN.search(m.group(1) + m.group(2)): pairs[g].add((m.group(1), m.group(2)))
    print("\n## 标题 + 副标题（HTML h1–h4 后紧跟 p，SwiftUI 相邻两个 Text）\n")
    print("| 模型 | 对数 | 副标题带把 |")
    for g, v in pairs.items():
        b = sum(1 for _, s in v if BA.search(s))
        print(f"| {g} | {len(v)} | {b}（{b/len(v)*100:.1f}%） |")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "extract": extract(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "report": report(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else: print(__doc__)
