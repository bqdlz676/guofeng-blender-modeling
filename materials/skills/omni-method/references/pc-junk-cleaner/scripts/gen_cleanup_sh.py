#!/usr/bin/env python3
"""根据清理项列表生成 macOS / Linux 垃圾清理 .sh 脚本。

用法:
    python3 gen_cleanup_sh.py --system macos --out clean.sh
    python3 gen_cleanup_sh.py --system linux --out clean.sh
"""
import argparse

MACOS_ITEMS = [
    ("用户缓存", "$HOME/Library/Caches/*"),
    ("临时文件", "/tmp/*"),
    ("用户日志", "$HOME/Library/Logs/*"),
]

LINUX_ITEMS = [
    ("临时文件", "/tmp/*"),
    ("用户缓存", "$HOME/.cache/*"),
    ("缩略图缓存", "$HOME/.cache/thumbnails/*"),
]


def build_script(system: str, items: list[tuple[str, str]]) -> str:
    lines = [
        "#!/usr/bin/env bash",
        f"# {system} 垃圾清理脚本（保守安全版）",
        "set -euo pipefail",
        "",
        'echo "================================================"',
        f'echo "  {system} 垃圾清理（保守安全版）"',
        'echo "================================================"',
        "",
    ]
    for i, (label, path) in enumerate(items, 1):
        lines += [
            f'echo "[{i}/{len(items)}] 清理 {label} ..."',
            f"rm -rf {path} 2>/dev/null || true",
            "",
        ]
    if system == "linux":
        lines += [
            'echo "[包管理] 清理包管理器缓存 ..."',
            'if command -v apt-get >/dev/null 2>&1; then apt-get clean 2>/dev/null || true; fi',
            'if command -v dnf >/dev/null 2>&1; then dnf clean all 2>/dev/null || true; fi',
            'if command -v pacman >/dev/null 2>&1; then pacman -Sc --noconfirm 2>/dev/null || true; fi',
            "",
        ]
    lines += [
        'echo "================================================"',
        'echo "  清理完成！"',
        'echo "================================================"',
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", choices=["macos", "linux"], required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    items = MACOS_ITEMS if args.system == "macos" else LINUX_ITEMS
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(build_script(args.system, items))
    print(f"已生成: {args.out}")


if __name__ == "__main__":
    main()
