@echo off
setlocal
cd /d "%~dp0"
if not exist "dist\torico.html" (
  node web\build.mjs
  if errorlevel 1 (
    echo Instale Node.js 22 ou superior e confira a pasta dados.
    pause
    exit /b 1
  )
)
start "" "%~dp0dist\torico.html"
