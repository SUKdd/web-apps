@echo off
chcp 936 >nul
title DeskMon 天气网页看板
setlocal
set "INDEX=%~dp0index.html"
echo.
echo   正在检查台式机链路...
curl -sf -m 4 -o NUL http://127.0.0.1:8777/health
if errorlevel 1 (echo   [提示] 看板不可达，页面会尝试直连回退。) else (echo   [OK] 链路正常)
echo   正在打开浏览器...
start "" "%INDEX%"
timeout /t 2 >nul