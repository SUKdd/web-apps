@echo off
chcp 936 >nul
title DeskMon Weather Web
setlocal
set "INDEX=%~dp0index.html"
echo.
echo   DeskMon weather dashboard
echo   Checking desktop tunnel...
curl -sf -m 4 -o NUL http://127.0.0.1:8777/health
if errorlevel 1 (
  echo   [warn] DeskMon not reachable, page will fallback.
) else (
  echo   [ok] DeskMon reachable
)
echo   Opening browser...
start "" "%INDEX%"
timeout /t 2 >nul