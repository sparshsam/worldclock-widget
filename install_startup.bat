@echo off
REM Install World Clock Widget to Windows Startup folder
REM Run this as the user who wants the widget at login

setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
set "SCRIPT_PATH=%SCRIPT_DIR%clock_widget.pyw"

if not exist "%SCRIPT_PATH%" (
    echo ERROR: clock_widget.pyw not found in %SCRIPT_DIR%
    echo Make sure this batch file is in the same folder as the widget.
    pause
    exit /b 1
)

REM Find pythonw.exe in PATH
where pythonw.exe >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: pythonw.exe not found in PATH.
    echo Make sure Python is installed and "Add Python to PATH" was checked.
    pause
    exit /b 1
)

for /f "delims=" %%i in ('where pythonw.exe') do set PYTHONW=%%i

REM Create shortcut in Startup folder
set "STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "SHORTCUT_PATH=%STARTUP_FOLDER%\WorldClockWidget.lnk"

REM Use PowerShell to create a proper shortcut
powershell -Command ^
    $WScriptShell = New-Object -ComObject WScript.Shell; ^
    $Shortcut = $WScriptShell.CreateShortcut('%SHORTCUT_PATH%'); ^
    $Shortcut.TargetPath = '%PYTHONW%'; ^
    $Shortcut.Arguments = '"%SCRIPT_PATH%"'; ^
    $Shortcut.WorkingDirectory = '%SCRIPT_DIR%'; ^
    $Shortcut.Description = 'World Clock Desktop Widget'; ^
    $Shortcut.Save()

if %ERRORLEVEL% EQU 0 (
    echo.
    echo SUCCESS: World Clock Widget added to Windows Startup!
    echo Shortcut created at: %SHORTCUT_PATH%
    echo.
    echo The widget will start automatically the next time you log in.
    echo To start it now, run:
    echo     pythonw "%SCRIPT_PATH%"
) else (
    echo ERROR: Failed to create startup shortcut.
)

pause
