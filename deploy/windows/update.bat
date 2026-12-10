@echo off
title L2Nyx - Update
cd /d "%~dp0"
echo Katebazei thn teleutaia ekdosh tou L2Nyx...
docker compose pull server secrets
docker compose up -d --wait --wait-timeout 900
pause
