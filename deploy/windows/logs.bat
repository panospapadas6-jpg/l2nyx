@echo off
title L2Nyx - Logs
cd /d "%~dp0"
docker compose logs --tail 200 -f server
