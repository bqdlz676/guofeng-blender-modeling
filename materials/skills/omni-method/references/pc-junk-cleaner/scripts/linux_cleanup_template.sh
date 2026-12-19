#!/usr/bin/env bash
# Linux 保守安全版垃圾清理脚本
# 用法: sudo bash linux_cleanup_template.sh   （部分项需 root）
set -euo pipefail

echo "================================================"
echo "  Linux 垃圾清理（保守安全版）"
echo "================================================"

# ---------- 临时文件 ----------
echo "[1/4] 清理 /tmp /var/tmp ..."
rm -rf /tmp/* 2>/dev/null || true
rm -rf /var/tmp/* 2>/dev/null || true

# ---------- 用户缓存 ----------
echo "[2/4] 清理用户缓存 ~/.cache ..."
if [ -d "$HOME/.cache" ]; then
    rm -rf "$HOME/.cache"/*
fi

# ---------- 包管理器缓存 ----------
echo "[3/4] 清理包管理器缓存 ..."
if command -v apt-get >/dev/null 2>&1; then
    apt-get clean 2>/dev/null || true
elif command -v dnf >/dev/null 2>&1; then
    dnf clean all 2>/dev/null || true
elif command -v pacman >/dev/null 2>&1; then
    pacman -Sc --noconfirm 2>/dev/null || true
fi

# ---------- 缩略图缓存 ----------
echo "[4/4] 清理缩略图缓存 ~/.cache/thumbnails ..."
if [ -d "$HOME/.cache/thumbnails" ]; then
    rm -rf "$HOME/.cache/thumbnails"/*
fi

echo "================================================"
echo "  清理完成！"
echo "================================================"
