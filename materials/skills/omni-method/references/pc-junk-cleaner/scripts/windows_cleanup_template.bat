@echo off
setlocal enabledelayedexpansion
chcp 65001>nul
title 电脑垃圾清理
echo ================================================
echo   电脑垃圾清理脚本（保守安全版）
echo   建议右键"以管理员身份运行"
echo ================================================
echo.

set /a FREED=0

rem ---------- Temp 临时文件 ----------
if exist "%TEMP%" (
    echo [1/6] 清理用户 Temp 临时文件...
    rd /s /q "%TEMP%" 2>nul
    if not exist "%TEMP%" mkdir "%TEMP%"
)
if exist "%LOCALAPPDATA%\Temp" (
    echo     清理 LOCALAPPDATA Temp...
    rd /s /q "%LOCALAPPDATA%\Temp" 2>nul
)

rem ---------- Windows Temp ----------
if exist "C:\Windows\Temp" (
    echo [2/6] 清理系统 Temp 临时文件...
    rd /s /q "C:\Windows\Temp" 2>nul
    if not exist "C:\Windows\Temp" mkdir "C:\Windows\Temp"
)

rem ---------- 回收站 ----------
echo [3/6] 清空回收站...
rd /s /q "C:\$Recycle.Bin" 2>nul

rem ---------- Windows 更新缓存 ----------
if exist "C:\Windows\SoftwareDistribution\Download" (
    echo [4/6] 清理 Windows 更新缓存...
    rd /s /q "C:\Windows\SoftwareDistribution\Download" 2>nul
    if not exist "C:\Windows\SoftwareDistribution\Download" mkdir "C:\Windows\SoftwareDistribution\Download"
)

rem ---------- 预读取 ----------
if exist "C:\Windows\Prefetch" (
    echo [5/6] 清理预读取文件...
    del /f /q "C:\Windows\Prefetch\*.*" 2>nul
)

rem ---------- 缩略图缓存 ----------
if exist "%LOCALAPPDATA%\Microsoft\Windows\Explorer" (
    echo [6/6] 清理缩略图缓存...
    del /f /q "%LOCALAPPDATA%\Microsoft\Windows\Explorer\thumbcache_*.db" 2>nul
)

echo.
echo ================================================
echo   清理完成！建议重启电脑以完全释放占用。
echo ================================================
pause
