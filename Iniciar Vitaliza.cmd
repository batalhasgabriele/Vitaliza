@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" -m streamlit run app/app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false --browser.serverAddress localhost
pause
