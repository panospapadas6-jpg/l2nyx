@echo off
cd /d "%~dp0"
docker compose logs --no-color --tail 3000 server > server-log.txt 2>&1
