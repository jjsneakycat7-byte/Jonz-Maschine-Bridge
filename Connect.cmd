@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "RUN=python"
python -c "import sys; assert sys.version_info >= (3,11) and sys.maxsize > 2**32" >nul 2>&1
if errorlevel 1 set "RUN=py -3"
%RUN% -c "import sys; assert sys.version_info >= (3,11) and sys.maxsize > 2**32" >nul 2>&1
if errorlevel 1 (
 echo Install 64-bit Python 3.11 or later and enable the Python launcher or PATH.
 pause
 exit /b 1
)
%RUN% connect.py
if errorlevel 1 (
 echo Setup failed. Review the error above.
 pause
 exit /b 1
)
pause
