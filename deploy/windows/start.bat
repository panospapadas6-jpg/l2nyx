@echo off
title L2Nyx - Start
cd /d "%~dp0"
docker image inspect l2nyx:local >nul 2>&1
if errorlevel 1 call build.bat
if errorlevel 1 goto fail
echo Ksekinaei o L2Nyx... (h prwth fora pairnei merika lepta)
docker compose up -d --wait --wait-timeout 900 > start-log.txt 2>&1
if errorlevel 1 goto fail
docker compose ps >> start-log.txt 2>&1
echo.
echo O L2Nyx trexei! Login: 127.0.0.1:2106  Game: 7777
echo L2NYX RUNNING >> start-log.txt
pause
exit /b 0
:fail
echo.
echo KATI PHGE STRAVA. Ta build-log.txt / start-log.txt exoun tis leptomereies.
docker compose logs --no-color --tail 200 >> start-log.txt 2>&1
pause
exit /b 1
