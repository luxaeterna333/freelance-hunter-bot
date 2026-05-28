@echo off
tasklist /fi "imagename eq pythonw.exe" | findstr pythonw >nul
if %errorlevel%==0 (
    echo [OK] Bot is running
) else (
    echo [X] Bot is NOT running
)
pause
