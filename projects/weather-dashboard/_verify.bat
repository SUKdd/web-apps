@echo off
chcp 936 >nul
dir /b C:\Users\SKDD\WeatherWeb
echo ---DESKTOP---
dir /b C:\Users\SKDD\Desktop\weather-web.bat
echo ---HEALTH---
curl -sf -m 4 http://127.0.0.1:8777/health
echo.
echo ---OPEN---
start "" C:\Users\SKDD\WeatherWeb\index.html
echo OPENED