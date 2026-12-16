@echo off
title AURA FRAME - Symbolic Frame-Based Intelligent System
echo ============================================================
echo   Starting AURA FRAME Intelligent System...
echo ============================================================
python -m pip install -r requirements.txt --quiet
python -m streamlit run app.py
pause
