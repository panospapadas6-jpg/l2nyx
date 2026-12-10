@echo off
title L2Nyx - Build
cd /d "%~dp0"
echo Ftiaxnetai o server L2Nyx apo ton kwdika (h prwth fora 5-15 lepta)...
docker build -t l2nyx:local build > build-log.txt 2>&1
if errorlevel 1 (
  echo APOTYXIA. To build-log.txt exei tis leptomereies.
  exit /b 1
)
echo BUILD OK
exit /b 0
