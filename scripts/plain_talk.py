#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kimi娘大白话：确定性改稿与自检脚本（仅标准库，无外部依赖）。
用法：
  从 stdin 读草稿清洗：python3 plain_talk.py            （JSON 输出 ok / reply / todo / next）
  第二次复核（兜底放行，防死循环）：python3 plain_talk.py --second
  查看本对话跑脚本的统计：python3 plain_talk.py --stats
"""
import argparse
import json
import os
import re
import sys

DEFAULT_STATS = "/mnt/agents/.kimi_plain_stats.json"

# 术语首次出现时自动补的人话解释（保持短，省 token）。代码块/链接/行内代码里不补。
GLOSSARY = [
    (r"(?<![A-Za-z_])tokens?(?![A-Za-z_])", "模型算字数和扣额度的基本单位"),
    (r"(?<![A-Za-z_])APIs?(?![A-Za-z_])", "软件之间互相传数据的接口"),
    (r"(?<![A-Za-z_])SDKs?(?![A-Za-z_])", "开发软件用的一套工具包"),
    (r"(?<![A-Za-z_])MCP(?![A-Za-z_])", "让 AI 接外部工具的一种插头标准"),
    (r"(?<![A-Za-z_])JSON(?![A-Za-z_])", "按固定格式写给程序读的数据文本"),
    (r"(?<![A-Za-z_])Hooks?(?![A-Za-z_])", "到固定时机自动运行的脚本机制"),
    (r"(?<![A-Za-z_])hooks?(?![A-Za-z_])", "到固定时机自动运行的脚本机制"),
    (r"(?<![A-Za-z_])Prompts?(?![A-Za-z_])", "你发给模型的指令"),
    (r"(?<![A-Za-z_])prompts?(?![A-Za-z_])", "你发给模型的指令"),
    (r"(?<![A-Za-z_])context(?![A-Za-z_])", "模型回答时能看到的聊天背景"),
    (r"(?<![A-Za-z_])CLI(?![A-Za-z_])", "靠敲命令行操作电脑的界面"),
    (r"(?<![A-Za-z_])GUI(?![A-Za-z_])", "用窗口和按钮点着操作的界面"),
    (r"(?<![A-Za-z_])proxy(?![A-Za-z_])", "在中间帮你转发和加工数据的一道程序"),
]

# 用户日常熟悉的词或型号名，不当陌生缩写拦。其余大写缩写第一次出现需带解释。
KNOWN_ACRONYMS = {
    "AI", "K", "K2", "K3", "K3.2", "API", "JSON", "MCP", "SDK", "Hooks", "Hook",
    "PC", "APP", "Pro", "Max", "DLSS", "MMO", "FPS", "RPG", "QQ", "CPU", "GPU",
    "URL", "CLI", "GUI", "UI", "HTTP", "SQL", "CSS", "HTML", "JS", "TS", "WSL",
    "BIOS", "VM", "BV", "UP", "B", "S", "A", "C", "D", "S2", "S3", "C01", "C02",
    "C03", "C04", "C05", "C06", "D1", "D3", "D4", "D5", "D6", "S1", "OK", "OKR",
}

# 安全的大白话替换（不改变事实、否定和逻辑关系）
PHRASE_MAP = [
    ("核心痛点", "主要难点"),
    ("痛点", "难点"),
    ("底层逻辑", "根本原因"),
    ("颗粒度", "细致程度"),
    ("心智模型", "思考方式"),
    ("执行抓手", "具体做法"),
    ("关键抓手", "关键办法"),
    ("抓手", "办法"),
    ("形成办法", "落到实处"),
    ("闭环", "完整流程"),
    ("维度", "方面"),
    ("链路", "流程"),
    ("赋能", "支持"),
]

FILLER_PHRASES = [
    "综上所述，", "综上所述", "总而言之，", "总而言之", "总的来说，",
    "值得注意的是，", "值得注意的是", "需要指出的是，", "需要指出的就是，",
    "众所周知，", "不难看出，", "首先，", "其次，",
]

BANNED_AUDIT_WORDS = [
    "综上所述", "总而言之", "值得注意的是", "赋能", "抓手", "底层逻辑",
    "颗粒度", "核心痛点", "痛点", "闭环", "心智模型", "维度", "链路",
]

STEP_WORDS = re.compile(
    r"点击|点「|点“|点开|点一下|打开|进入|输入|填入|运行|执行|安装|勾选|选择|设置|设为|改成|重启|下载|复制|粘贴|登录|搜索|保存|返回|查看|先看|再看|再做|等待|切换|确认|解压|上传|删除"
)

NEXT_HINT = "只在用户要求洗稿/验稿时用本脚本；日常聊天别每轮跑脚本，省 token。"


def stats_path():
    return os.environ.get("KIMI_PLAIN_STATS", DEFAULT_STATS)


def bump_stat(key):
    p = stats_path()
    data = {"total": 0, "unchanged_ok": 0, "auto_fixed_ok": 0, "needed_second": 0, "second_ok": 0}
    try:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                data.update(json.load(f))
    except Exception:
        pass
    data["total"] = data.get("total", 0) + 1
    data[key] = data.get(key, 0) + 1
    try:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def protect(text):
    """把不能动的片段换成占位符，清洗完再原样放回。"""
    store = []

    def _sub(pattern, s):
        def repl(m):
            store.append(m.group(0))
            return f"\x00P{len(store)-1}\x00"
        return re.sub(pattern, repl, s, flags=re.DOTALL)

    text = _sub(r"<REF>[\s\S]*?</REF>", text)
    text = _sub(r"```[\s\S]*?```", text)
    text = _sub(r"\[[^\]\n]+\]\(https?://[^)\s]+\)", text)
    text = _sub(r"`[^`\n]+`", text)
    text = _sub(r"https?://[^\s)）\]]+", text)
    return text, store


def restore(text, store):
    # 反向替换以防嵌套索引歧义（本脚本占位符互不嵌套，正序即可）
    for i, chunk in enumerate(store):
        text = text.replace(f"\x00P{i}\x00", chunk)
    return text


def strip_wrapper(s):
    s = s.strip()
    s = re.sub(r"^[-—:：，,、\s]+", "", s)
    s = re.sub(r"[；;，,。\s]+$", "", s)
    return s.strip()


def table_to_prose(lines):
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(re.match(r"^:?-{2,}:?$", c or "---") for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return ""
    headers = rows[0]
    out = []
    for r in rows[1:]:
        if not r:
            continue
        head = r[0] or "这一项"
        parts = []
        for h, v in zip(headers[1:], r[1:]):
            if v and h:
                parts.append(f"{h}{v}" if v.startswith(("是", "在", "有", "能", "可")) else f"{h}是{v}")
            elif v:
                parts.append(v)
        out.append(f"{head}，" + "，".join(parts) if parts else head)
    return "。".join(out) + ("。" if out else "")


def is_step_item(s):
    if "，" in s and 0 < s.index("，") <= 7:
        s = s.split("，", 1)[1]
    if STEP_WORDS.search(s):
        return True
    if "\x00P" in s and re.search(r"(/|\.py|\.toml|--|sudo|python|npm|cd )", s):
        return True
    return False


def clean_items(items):
    cleaned = []
    for it in items:
        it = strip_wrapper(it)
        # 把 “短标签：内容” 改成自然句子 “短标签，内容”
        it = re.sub(r"^([^：:，。：]{2,10})[：:]\s*(?=\S)", r"\1，", it, count=1)
        it = strip_wrapper(it)
        if it:
            cleaned.append(it)
    return cleaned


def format_prose_structure(text):
    # 把跟在句号/汉字后面没换行的 Markdown 标题强制断开成独立行
    text = re.sub(r"(?<![\s#])(#{1,6}\s+)", r"\n\n\1", text)
    lines = text.split("\n")
    # 先把加粗符号从非代码行里清掉（代码块已被保护占位）
    lines = [ln.replace("**", "").replace("__", "") for ln in lines]
    out = []
    i = 0
    n = len(lines)

    while i < n:
        ln = lines[i].rstrip()
        s = ln.strip()

        if not s or re.match(r"^([-*_]\s*){3,}$", s):
            if out and out[-1] != "":
                out.append("")
            i += 1
            continue

        # Markdown 表格转人话句子
        if s.startswith("|") and s.endswith("|"):
            tbl = []
            while i < n and lines[i].strip().startswith("|"):
                tbl.append(lines[i])
                i += 1
            para = table_to_prose(tbl)
            if para:
                out.append(para)
            out.append("")
            continue

        # Markdown 标题去 # 和序号，标记为待并入下段的引导语
        m_head = re.match(r"^#{1,6}\s+(.+)$", s)
        if m_head:
            h = m_head.group(1).strip()
            h = re.sub(r"^[一二三四五六七八九十百]+[、.．]\s*", "", h)
            h = h.strip(" ：:。）)")
            out.append("\x00H\x00" + h)
            out.append("")
            i += 1
            continue

        # 列表处理：操作步骤保留编号，观点罗列揉进自然段
        m_bul = re.match(r"^([-*•]|\d+[.、])\s+(.+)$", s)
        if m_bul:
            items = []
            while i < n:
                mi = re.match(r"^\s*([-*•]|\d+[.、])\s+(.+)$", lines[i])
                if not mi:
                    break
                items.append(mi.group(2))
                i += 1
            items = clean_items(items)
            if not items:
                out.append("")
                continue
            step_votes = sum(1 for it in items if is_step_item(it))
            keep_steps = step_votes * 2 >= len(items) and len(items) >= 2
            if keep_steps:
                for idx, it in enumerate(items, 1):
                    if not it.endswith(("。", "！", "？")):
                        it += "。"
                    out.append(f"{idx}. {it}")
                out.append("")
            else:
                buf = []
                for it in items:
                    if not it.endswith(("。", "！", "？")):
                        it = it.rstrip("。；，") + "。"
                    buf.append(it)
                out.append("".join(buf))
                out.append("")
            continue

        # 普通段落：去引用符号 >
        s = re.sub(r"^>\s*", "", s)
        out.append(s)
        i += 1

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    # 第二轮：把短的引导标题自然并进下一段开头，不留下小标题行
    blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    merged = []
    k = 0
    while k < len(blocks):
        b = blocks[k]
        if b.startswith("\x00H\x00"):
            h = b[3:].strip()
            if k + 1 < len(blocks):
                nxt = blocks[k + 1]
                if re.match(r"^\d+[.、]\s", nxt):
                    merged.append(h + "：")
                    k += 1
                    continue
                if (not nxt.startswith("\x00P")) and (not nxt.startswith("\x00H\x00")):
                    merged.append(h + "，" + nxt)
                    k += 2
                    continue
            merged.append(h + "。" if h and h[-1] not in "。！？：" else h)
            k += 1
            continue
        merged.append(b)
        k += 1
    final_joined = "\n\n".join(merged)
    final_joined = re.sub(r"(：)\n\n(?=\d+[.、]\s)", r"\1\n", final_joined)
    return final_joined.strip()


def apply_prose_edits(text):
    # 段落开头客套（只删纯寒暄与“下面来分析”预告）
    text = re.sub(r"^\s*(?:好的|好嘞|行嘞|没问题|当然可以|收到|明白了|明白|了解了|嗯嗯)[，,、～~！!。\s]+(?=\S)", "", text, count=1)
    text = re.sub(r"^(?:我)?(?:来|这就)?帮你(?:看一下|看看|分析一下|分析|讲讲|查查)[，,。]\s*", "", text, count=1)
    text = re.sub(
        r"^(?:下面|接下来)(?:我|我们)?(?:来|将|要)?[^。！？\n]{0,18}(?:分析|梳理|说明|解释|讲讲|说说|介绍)(?:一下)?[。：:]?\s*",
        "",
        text,
        count=1,
    )
    text = re.sub(r"^(?:我|我这就|让我)?来?(?:帮你|给你)?(?:梳理|整理|看看|分析|讲|说|拆解)一下?[。，,]\s*", "", text, count=1)
    text = re.sub(r"^(?:我|我这就|让我)(?:来|这就)?(?:帮你|给你)[^。！？\n]{1,20}[。，,]\s*(?=\S)", "", text, count=1)
    text = re.sub(r"^关于(?:这个|这)?(?:问题|话题)[，,、：:]\s*", "", text, count=1)
    text = re.sub(r"^(?:下面|接下来)(?:我|我们)?[^。！？\n]{0,12}(?:详细)?(?:说明|解释|介绍)一下?[。：:]\s*", "", text, count=1)
    text = re.sub(r"^(?:这是|以下是)[^。\n]{0,22}(?:的分析|优化建议|方案|的回答|说明)[。！!]\s*", "", text, count=1)

    for a, b in PHRASE_MAP:
        text = text.replace(a, b)
    for f in FILLER_PHRASES:
        text = text.replace(f, "")

    # 结尾客套：按整句/整行从末尾剥，绝不留下半截“最后”
    tail_clause = re.compile(
        r"(?:希望[^。！？\n]{0,20}(?:帮助|有用)|如果[^。！？\n]{0,15}(?:问题|疑问)|"
        r"欢迎[^。！？\n]{0,10}(?:问我|联系)|随时[^。！？\n]{0,6}(?:问我|联系)|还有[^。！？\n]{0,6}吗|有什么想聊的)[^。！？\n]{0,12}"
    )
    for _ in range(8):
        stripped = text.rstrip(" \t\n。！!！，,；;")
        # 取最后一个句号/换行之后的片段判断是不是纯客套
        m_split = list(re.finditer(r"[。！？\n]", stripped))
        last_seg_start = m_split[-1].end() if m_split else 0
        last_seg = stripped[last_seg_start:]
        # 最后一句很短且含客套词，整句剥掉
        if len(last_seg) <= 32 and tail_clause.search(last_seg):
            base = stripped[:last_seg_start].rstrip(" \t\n")
            text = base + ("。",) [0] if base and not base.endswith(("。", "！", "？")) else base
            continue
        # 尾段末尾在逗号后跟着半截客套（如 “，最后” 或 “，希望对你有帮助”）
        m_comma = list(re.finditer(r"[，,]", stripped))
        if m_comma:
            after_c = stripped[m_comma[-1].end():]
            if len(after_c) <= 20 and (tail_clause.search(after_c) or re.fullmatch(r"(?:最后|首先|其次|总之)?", after_c.strip())):
                base = stripped[:m_comma[-1].start()].rstrip(" \t\n，,；;")
                if base and not base.endswith(("。", "！", "？")):
                    base += "。"
                text = base
                continue
        text = stripped + ("。",) [0] if stripped and not stripped.endswith(("。", "！", "？")) and not stripped.startswith("\x00") else stripped
        break

    text = text.replace("✅", "").replace("❌", "").replace("⚠️", "注意：")

    # 首次出现的词典术语自动补人话括号（紧跟已有解释的不重复加）
    for pat, exp in GLOSSARY:
        m = re.search(pat, text)
        if m:
            before = text[max(0, m.start() - 14):m.start()]
            after = text[m.end():m.end() + 45]
            if re.match(r"^[^（(。！？\n]{0,3}[（(][^）)\n]{2,40}[）)]", after):
                continue
            if re.search(r"(?:也就是|就是|指的是|即|指)\s*$", before):
                continue
            tail_after = re.sub(r"^ +(?=[一-龥（(])", "", text[m.end():])
            text = text[:m.end()] + f"（{exp}）" + tail_after

    text = re.sub(r"（\s*）", "", text)
    text = re.sub(r"([一-龥]) +(?=[（(])", r"\1", text)
    text = re.sub(r"(?<=[一-龥]) +(?=[一-龥])", "", text)
    text = text.replace("，。", "。").replace("。。", "。").replace("：。", "。").replace("：，", "：")
    text = re.sub(r"(?<!^) {2,}", " ", text, flags=re.MULTILINE)
    text = re.sub(r"\n[，。；：]+", "\n", text)
    return text.strip()


def find_issues(cleaned_prose, second=False):
    issues = []
    if re.search(r"(?m)^\s*#{1,6}\s", cleaned_prose) or re.search(r"[。！？]#{1,6}\s", cleaned_prose):
        issues.append("还有带 # 的 Markdown 标题没清掉")
    if "**" in cleaned_prose:
        issues.append("还有 ** 加粗符号没清掉")
    for w in BANNED_AUDIT_WORDS:
        if w in cleaned_prose:
            issues.append(f"还有套话或大词「{w}」，换成大白话")
    if len(cleaned_prose.strip()) > 12 and re.search(r"(?m)^\s*(?:好的|没问题|当然可以|希望对你有帮助)", cleaned_prose):
        issues.append("开头或结尾还有客套话")
    for m in re.finditer(r"(?<![A-Za-z_])[A-Z]{3,6}(?![A-Za-z_])", cleaned_prose):
        w = m.group(0)
        if w in KNOWN_ACRONYMS:
            continue
        after = cleaned_prose[m.end():m.end() + 45]
        before = cleaned_prose[max(0, m.start() - 15):m.start()]
        # 后面 3 字内开括号并在 40 字内闭合，即视为已解释
        if re.match(r"^[^（(。！？\n]{0,3}[（(][^）)\n]{2,40}[）)]", after) or re.search(r"(?:就是|指|即|也就是)\s*$", before):
            continue
        issues.append(f"英文缩写「{w}」没用人话解释，在它后面补个短括号说明它是干嘛的")
        break
    for sent in re.split(r"[。！？\n]", cleaned_prose):
        for seg in re.split(r"[，、；：]", sent):
            if len(seg) > 120:
                issues.append("有一句话一口气超过 120 字没标点，拆成两三句短话")
                break
    return issues


def process_draft(draft, second=False):
    protected, store = protect(draft)
    shaped = format_prose_structure(protected)
    edited = apply_prose_edits(shaped)
    issues = find_issues(edited, second=second)
    final_text = restore(edited, store).strip()

    ok = True if second else (len(issues) == 0)
    out = {
        "ok": ok,
        "changed": final_text != draft.strip(),
        "next": NEXT_HINT,
    }
    if ok:
        # 没变时不回传长文本，省工具输出 token；模型原样发自己草稿即可
        if out["changed"]:
            out["reply"] = final_text
            out["note"] = "直接把 reply 原样发给用户，一字不改、不加开场白和结尾。"
        else:
            out["note"] = "草稿已符合大白话规矩，直接发原草稿。"
        bump_stat("second_ok" if second else ("auto_fixed_ok" if out["changed"] else "unchanged_ok"))
    else:
        out["reply"] = final_text  # 已洗好的底子，模型只按 todo 补改指定点后直接发给用户，不再跑第二次脚本
        out["todo"] = issues[:3]
        out["note"] = "以 reply 为底，只把 todo 指出的那一两处改成人话，然后直接发给用户；不要再跑第二次脚本，省 token。"
        bump_stat("needed_second")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--second", action="store_true")
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()

    if args.stats:
        p = stats_path()
        data = {"total": 0, "unchanged_ok": 0, "auto_fixed_ok": 0, "needed_second": 0, "second_ok": 0}
        if os.path.exists(p):
            try:
                data.update(json.load(open(p, "r", encoding="utf-8")))
            except Exception:
                pass
        data["note"] = "只统计实际跑过脚本的轮次：一次放行=unchanged_ok+auto_fixed_ok；没跑脚本的轮次这里统计不到。"
        print(json.dumps(data, ensure_ascii=False))
        return

    draft = sys.stdin.read()
    if not draft.strip():
        print(json.dumps({"ok": True, "empty": True}, ensure_ascii=False))
        return
    result = process_draft(draft, second=args.second)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
