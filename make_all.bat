@echo off
setlocal

echo == STEP 1: Building EXE with PyInstaller ==
call compile.bat

echo.
echo == STEP 2: Building Installer with Inno Setup ==
set "INNO_PATH=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"

if exist "%INNO_PATH%" (
    echo Found Inno Setup, building installer...
    "%INNO_PATH%" installer_script.iss
    echo.
    echo Done! Final installer is in the 'Output' folder.
) else (
    echo.
    echo WARNING: Inno Setup 6 was not found in the default location.
    echo To create the installer, please install Inno Setup 6 and run installer_script.iss manually.
    echo You can download it for free from: https://jrsoftware.org/isdl.php
)

pause
