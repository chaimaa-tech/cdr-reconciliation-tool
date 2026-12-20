@echo off
setlocal

REM Always run from the project root so .env, templates, static files,
REM and other relative paths resolve consistently.
cd /d "%~dp0"

REM Check that the project's virtual environment exists.
if not exist "cdr\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found at "cdr".
    echo Create it with: python -m venv cdr
    echo Then install dependencies with: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate the virtual environment.
call "cdr\Scripts\activate.bat"

REM Start the Flask application from the project root.
python "scripts\app.py"

REM Keep the window open if the application exits or reports an error.
echo.
echo Flask application stopped.
pause
