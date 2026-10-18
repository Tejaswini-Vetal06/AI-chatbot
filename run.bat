@echo off
title ChatGPT Clone - Local AI
echo ===================================================
echo             Launching ChatGPT Local AI
echo ===================================================
echo.
echo Checking dependencies...
python -m pip install -r requirements.txt --quiet
echo Starting Streamlit app...
echo.
python -m streamlit run app.py
pause

