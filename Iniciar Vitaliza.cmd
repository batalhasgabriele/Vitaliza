@echo off
cd /d "%~dp0"
echo Iniciando Vitaliza - Central de retencao...
echo Se o navegador nao abrir automaticamente, acesse: http://localhost:8501
start "" /b cmd /c "timeout /t 3 /nobreak >nul & start "" http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app/app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false --browser.serverAddress localhost
pause
