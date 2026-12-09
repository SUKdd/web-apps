@echo off
rem 首次使用 / 登录态失效时运行：弹出 Edge 登录 TRAE，登录成功后自动写入额度数据
set "PY=C:\Users\SKDD.I5-14600KF-SKDD\AppData\Roaming\TRAE SOLO CN\ModularData\ai-agent\vm\tools\python\python.exe"
set "PYTHONPATH=%~dp0libs"
"%PY%" "%~dp0fetch_quota.py" --login
pause
