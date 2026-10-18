@echo off
title ChatGPT Clone - Local AI
cd /d "%~dp0"
echo ===================================================
echo             Launching ChatGPT Local AI
echo ===================================================
echo Workspace: %CD%
echo Port: 8510
echo.
echo Checking dependencies...
python -m pip install -r requirements.txt --quiet
echo Starting Streamlit app on port 8510...
echo.
python -m streamlit run app.py --server.port 8510
pause
