@echo off
title L2Nyx - Start
cd /d "%~dp0"
echo Ksekinaei o L2Nyx... (h prwth fora pairnei merika lepta)
docker compose up -d --wait --wait-timeout 900
if errorlevel 1 (
  echo.
  echo KATI PHGE STRAVA. Steile auto to parathyro ston Claude.
) else (
  echo.
  echo O L2Nyx trexei! Login: 127.0.0.1:2106  Game: 7777
)
pause
