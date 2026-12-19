#!/usr/bin/env python3
"""防泄漏自检：扫描改动的文件或 unified diff 的新增行，命中「显形」典故词就报错。

用法：
  python3 check_leak.py <file|dir> [...]
  python3 check_leak.py --diff <diff 文件>     # 只看新增行（+ 开头）
  python3 check_leak.py -                    # 从标准输入读 diff

退出码：0 干净；1 有命中（逐条打印 路径:行: 命中词 | 原行）；2 用法/读文件错误。
只要不改产品里的文案、命名、提交信息，这个脚本永远该是干净的。
"""

import os
import re
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CN_TERMS = [
    "庄子", "逍遥游", "齐物论", "天人合一", "齐物", "心斋", "坐忘", "无待", "有待",
    "物化", "鲲鹏", "大鹏", "蜩与学鸠", "天籁", "地籁", "人籁", "庖丁", "浑沌",
    "梦蝶", "蝴蝶梦", "罔两", "养生主", "应帝王", "知北游", "德充符", "大宗师", "人间世",
]

# xiaoyaojin（逍遥津）是真实古地名（合肥逍遥津战役数据），不判泄漏。
EN_RE = re.compile(
    r"\b(?:xiaoyao(?!jin)\w*|zhuang\w*|wudai\w*|wuhua\w*|qiwu\w*|kunpeng\w*|xinzhai\w*|zuowang\w*|zhai[A-Za-z0-9_]*)\b",
    re.IGNORECASE,
)

SKIP_DIRS = {".git", "build", ".gradle", "node_modules", ".idea", "__pycache__",
             "assets", "data", "data_packs", "sources_chunks", "archive", "reports"}
SKIP_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".so", ".jar", ".apk", ".zip", ".dex", ".ttf", ".otf", ".pdf"}


def scan_line(text, lineno, label, hits):
    for term in CN_TERMS:
        if term in text:
            hits.append((label, lineno, term, text.rstrip("\n")))
    for m in EN_RE.finditer(text):
        hits.append((label, lineno, m.group(0), text.rstrip("\n")))


def scan_file(path):
    hits = []
    # 二进制（git index、图片、归档等）不判：看头 4KB 有没有 NUL。
    with open(path, "rb") as bf:
        if b"\x00" in bf.read(4096):
            return hits
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, 1):
            scan_line(line, i, path, hits)
    return hits


def scan_diff(stream, label):
    hits = []
    lineno = 0
    for line in stream:
        lineno += 1
        if line.startswith("+") and not line.startswith("+++"):
            scan_line(line[1:], lineno, label, hits)
    return hits


def iter_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            ext = os.path.splitext(name)[1].lower()
            if ext in SKIP_EXTS:
                continue
            p = os.path.join(dirpath, name)
            if os.path.abspath(p).startswith(SKILL_DIR + os.sep):
                continue  # 技能自身允许出现这些词
            yield p


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    hits = []
    if argv[1] == "--diff":
        if len(argv) < 3:
            print("缺少 diff 文件路径", file=sys.stderr)
            return 2
        with open(argv[2], "r", encoding="utf-8", errors="replace") as f:
            hits = scan_diff(f, argv[2])
    elif argv[1] == "-":
        hits = scan_diff(sys.stdin, "<stdin>")
    else:
        for arg in argv[1:]:
            if not os.path.exists(arg):
                print("路径不存在: " + arg, file=sys.stderr)
                return 2
            if os.path.isdir(arg):
                for p in iter_files(arg):
                    hits.extend(scan_file(p))
            else:
                hits.extend(scan_file(arg))
    if hits:
        for label, lineno, term, line in hits:
            print("%s:%d: [%s] %s" % (label, lineno, term, line.strip()[:160]))
        print("LEAK: 命中 %d 处，按 SKILL.md §0 铁律 1 删掉或改名" % len(hits))
        return 1
    print("OK: 无显形泄漏")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))