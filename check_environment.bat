@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Project environment is missing. Run run_windows.bat first.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
echo Active interpreter:
python --version
where python
echo.
python -m pip show streamlit pandas plotly SQLAlchemy psycopg python-dotenv
echo.
python -c "import streamlit, pandas, plotly, sqlalchemy, psycopg, dotenv; print('Environment check passed.')"
if errorlevel 1 (
  echo Environment check failed.
  pause
  exit /b 1
)
echo Environment is ready.
pause
