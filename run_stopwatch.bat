@echo off
setlocal

set "APP_DIR=%~dp0"
set "PY_CMD="

where /q py
if %errorlevel%==0 set "PY_CMD=py -3"
if not defined PY_CMD (
  where /q python
  if %errorlevel%==0 set "PY_CMD=python"
)
if not defined PY_CMD (
  where /q python3
  if %errorlevel%==0 set "PY_CMD=python3"
)

if not defined PY_CMD (
  echo Python not found. Install Python from python.org or the Microsoft Store.
  pause
  exit /b 1
)

%PY_CMD% "%APP_DIR%main.py"
if errorlevel 1 pause
