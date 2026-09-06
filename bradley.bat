@echo off
setlocal

REM Bradley Quant -- launcher
REM Mirrors the Bradley Analytics bradley.bat pattern: run once with .\bradley.bat

set MARKER=.installed

if not exist %MARKER% (
    echo Installing dependencies for the first run...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Dependency install failed. Fix the error above and run .\bradley.bat again.
        exit /b 1
    )
    echo. > %MARKER%
)

python python\main.py
