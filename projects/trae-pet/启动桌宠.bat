@echo off
rem 启动 TRAE 额度桌宠（无控制台窗口）
start "" /min powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0pet.ps1"
