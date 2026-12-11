@echo off
title L2Nyx - Update
cd /d "%~dp0"
call build.bat
if errorlevel 1 (pause & exit /b 1)
docker compose up -d --wait --wait-timeout 900 > start-log.txt 2>&1
rem Old server images and build leftovers fill the disk, remove them (the database stays)
docker image prune -f >nul 2>&1
docker builder prune -f >nul 2>&1
docker compose ps
pause
