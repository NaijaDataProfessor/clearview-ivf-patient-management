@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_EXE=C:\Users\Data Professor\AppData\Local\Programs\Python\Python314\python.exe"

echo ==================================================
echo ClearView IVF - Python 3.14 Streamlit Launcher
echo ==================================================
echo.

if not exist "%PYTHON_EXE%" (
    echo ERROR: Python 3.14 was not found at:
    echo %PYTHON_EXE%
    echo Please send this message to support.
    pause
    exit /b 1
)

echo Checking Python installation...
"%PYTHON_EXE%" --version
if errorlevel 1 (
    echo ERROR: Python 3.14 could not start.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating a clean Python 3.14 virtual environment...
    "%PYTHON_EXE%" -m venv .venv
    if errorlevel 1 (
        echo ERROR: Could not create virtual environment.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo ERROR: Could not activate the virtual environment.
    pause
    exit /b 1
)

echo.
echo Active project interpreter:
python --version
where python

echo.
echo Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade failed. Check internet connectivity.
    pause
    exit /b 1
)

echo.
echo Installing Python 3.14-compatible pre-built wheels...
python -m pip install --only-binary=:all: -r requirements.txt
if errorlevel 1 (
    echo ERROR: Dependency installation failed.
    echo The app has NOT been started. Share this complete error output.
    pause
    exit /b 1
)

if not exist ".env" (
    copy ".env.example" ".env" >nul
    if errorlevel 1 (
        echo ERROR: Could not create .env file.
        pause
        exit /b 1
    )
)

echo.
echo Verifying required imports...
python -c "import streamlit, pandas, plotly, sqlalchemy, psycopg, dotenv; print('All required packages imported successfully.')"
if errorlevel 1 (
    echo ERROR: Import verification failed. The app has NOT been started.
    pause
    exit /b 1
)

echo.
echo Starting ClearView IVF...
echo Local URL: http://localhost:8501
echo Use Ctrl+C in this window to stop the application.
echo.
python -m streamlit run app.py
pause
endlocal
