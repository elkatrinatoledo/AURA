#!/usr/bin/env bash
echo "Starting AURA FRAME Intelligent System..."
python3 -m pip install -r requirements.txt --quiet
python3 -m streamlit run app.py
