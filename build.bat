@echo off
REM SPDX-License-Identifier: GPL-3.0-or-later
REM Rebuild de dist\Todo96.exe (Python 3.10+ avec pillow et pyinstaller)
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    set "PY=py -3"
) else (
    set "PY=python"
)

%PY% make_icon.py || exit /b 1
%PY% -m PyInstaller --noconfirm --clean Todo96.spec || exit /b 1

echo.
echo Build termine : dist\Todo96.exe
endlocal
