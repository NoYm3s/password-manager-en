#!/bin/bash
# Quick launch of GUI version (without building)

cd /Users/noym3s/password_manager_en

if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Create with: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

source venv/bin/activate
python gui_password_manager.py
