@echo off
title L2Nyx - Katharismos Docker
cd /d "%~dp0"
echo Svinontai ta palia builds tou server (h vash dedomenwn MENEI)...
docker builder prune -af
docker image prune -af
docker container prune -f
echo.
echo Etoimo. Twra trexe to update.
pause
