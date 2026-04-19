@echo off
echo Installing dependencies...
pip install pyinstaller
echo Building PuckPulse executable...
pyinstaller --clean PuckPulse.spec
echo Done! The executable is in the 'dist' folder.
pause
