@echo off
rem =====================================================================
rem  Builds FloatingClock.exe - one file that runs on any Windows PC
rem  without Python.  Needs Python 3.9+ on THIS computer, once, to build.
rem
rem  Double-click this file.            gives   FloatingClock.exe (single file)
rem  build_exe.bat folder               gives   dist\FloatingClock folder (starts faster,
rem                                              and antivirus programs object less)
rem
rem  (The same build runs on GitHub: push a tag like v1.0.0, see .github\workflows)
rem =====================================================================
setlocal
cd /d "%~dp0"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
    echo Python 3 was not found. Install it from python.org ^(tick "Add python.exe to PATH"^) and run this again.
    pause
    exit /b 1
)

for %%F in (floating_clock.pyw fonts\Shabnam.ttf fonts\Shabnam-OFL-License.txt assets\clock_dark.ico) do (
    if not exist "%%F" (
        echo Missing file: %%F ^(run this from the repository folder^)
        pause
        exit /b 1
    )
)

echo Installing / updating PyInstaller ...
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 goto fail

set "MODE=--onefile"
if /i "%~1"=="folder" set "MODE=--onedir"

echo Building ...
%PY% -m PyInstaller --noconfirm --clean %MODE% --noconsole --name FloatingClock ^
    --icon "assets\clock_dark.ico" ^
    --add-data "fonts\Shabnam.ttf;." ^
    --add-data "fonts\Shabnam-OFL-License.txt;." ^
    --add-data "assets\clock_dark.ico;." ^
    floating_clock.pyw
if errorlevel 1 goto fail

if /i "%~1"=="folder" (
    echo.
    echo Done: dist\FloatingClock\FloatingClock.exe   ^(copy the whole dist\FloatingClock folder^)
) else (
    copy /y "dist\FloatingClock.exe" "FloatingClock.exe" >nul
    rmdir /s /q build dist 2>nul
    del /q FloatingClock.spec 2>nul
    echo.
    echo Done: FloatingClock.exe   ^(this one file is all you need - copy it anywhere^)
)
echo.
echo Start it by double-clicking. The first time it runs it adds itself to Windows startup ^(switch off: Ctrl + right-click -^> "Start with Windows"^).
pause
exit /b 0

:fail
echo.
echo The build failed - see the messages above.
pause
exit /b 1
