@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo       RJ PC Optimizer - Installer Build
echo ========================================

where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher was not found. Install Python 3.10 or newer.
  pause
  exit /b 1
)

py -m pip install --upgrade pip
if errorlevel 1 goto :failed
py -m pip install -r requirements.txt
if errorlevel 1 goto :failed

py -m PyInstaller --noconfirm --clean --windowed --onedir --name RJPCOptimizer --collect-all customtkinter --collect-all darkdetect --collect-all packaging main.py
if errorlevel 1 goto :failed

set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
  echo Inno Setup 6 was not found.
  echo Install it from https://jrsoftware.org/isinfo.php and run this script again.
  pause
  exit /b 1
)

"%ISCC%" installer\RJPCOptimizer.iss
if errorlevel 1 goto :failed

echo.
echo Installer created in dist\installer\RJ-PC-Optimizer-Setup.exe
pause
exit /b 0

:failed
echo.
echo Build failed. Review the error above.
pause
exit /b 1
