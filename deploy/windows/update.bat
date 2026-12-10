@echo off
title L2Nyx - Update
cd /d "%~dp0"
call build.bat
if errorlevel 1 (pause & exit /b 1)
docker compose up -d --wait --wait-timeout 900 > start-log.txt 2>&1
docker compose ps
pause
