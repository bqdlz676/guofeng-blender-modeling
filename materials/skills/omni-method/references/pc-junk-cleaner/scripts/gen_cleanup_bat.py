#!/usr/bin/env python3
"""根据清理项列表生成 Windows 垃圾清理 .bat 脚本。

用法:
    python3 gen_cleanup_bat.py --name 清理C盘 --out clean.bat [--items "path1,path2"]

说明:
    每个 item 为要 rd /s /q 清理的目录路径（含环境变量占位如 %TEMP%）。
    不传 --items 时使用内置保守安全项。
"""
import argparse
import os

SAFE_ITEMS = [
    ("用户Temp", "%TEMP%"),
    ("系统Temp", "C:\\Windows\\Temp"),
    ("回收站", "C:\\$Recycle.Bin"),
    ("Windows更新缓存", "C:\\Windows\\SoftwareDistribution\\Download"),
    ("预读取", "C:\\Windows\\Prefetch"),
    ("缩略图缓存", "%LOCALAPPDATA%\\Microsoft\\Windows\\Explorer"),
]


def build_script(name: str, items: list[tuple[str, str]], deep: bool) -> str:
    lines = [
        "@echo off",
        "setlocal enabledelayedexpansion",
        "chcp 65001>nul",
        f"title {name}",
        "echo ================================================",
        f"echo   {name}" + ("（深度清理）" if deep else "（保守安全版）"),
        "echo   建议右键以管理员身份运行",
        "echo ================================================",
        "echo.",
    ]
    for i, (label, path) in enumerate(items, 1):
        lines += [
            f"if exist \"{path}\" (",
            f"    echo [{i}/{len(items)}] 清理 {label} ...",
            f"    rd /s /q \"{path}\" 2>nul",
            f"    if not exist \"{path}\" mkdir \"{path}\"",
            ")",
        ]
    lines += [
        "echo.",
        "echo ================================================",
        "echo   清理完成！建议重启电脑以完全释放占用。",
        "echo ================================================",
        "pause",
    ]
    return "\r\n".join(lines) + "\r\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="电脑垃圾清理")
    ap.add_argument("--out", required=True)
    ap.add_argument("--items", help="逗号分隔的目录路径列表")
    ap.add_argument("--deep", action="store_true", help="标记为深度清理")
    args = ap.parse_args()

    if args.items:
        items = [(p.strip(), p.strip()) for p in args.items.split(",") if p.strip()]
    else:
        items = SAFE_ITEMS

    script = build_script(args.name, items, args.deep)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.write(script)
    print(f"已生成: {args.out}（{len(items)} 个清理项）")


if __name__ == "__main__":
    main()
