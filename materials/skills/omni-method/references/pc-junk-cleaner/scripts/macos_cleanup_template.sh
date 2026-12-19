#!/usr/bin/env bash
# macOS 保守安全版垃圾清理脚本
# 用法: bash macos_cleanup_template.sh   （部分项需 sudo）
set -euo pipefail

echo "================================================"
echo "  macOS 垃圾清理（保守安全版）"
echo "================================================"

# ---------- 用户缓存 ----------
echo "[1/3] 清理用户缓存 ~/Library/Caches ..."
if [ -d "$HOME/Library/Caches" ]; then
    rm -rf "$HOME/Library/Caches"/*
fi

# ---------- 临时文件 ----------
echo "[2/3] 清理临时文件 /tmp /var/tmp ..."
rm -rf /tmp/* 2>/dev/null || true
rm -rf /var/tmp/* 2>/dev/null || true

# ---------- 日志 ----------
echo "[3/3] 清理用户日志 ~/Library/Logs ..."
if [ -d "$HOME/Library/Logs" ]; then
    rm -rf "$HOME/Library/Logs"/*
fi

echo "================================================"
echo "  清理完成！"
echo "================================================"
