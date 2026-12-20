@echo off
cd /d "%~dp0"
echo Iniciando Vitaliza - Revisao humana local...
echo Se o navegador nao abrir automaticamente, acesse: http://localhost:8502
start "" /b cmd /c "timeout /t 3 /nobreak >nul & start "" http://localhost:8502"
".venv\Scripts\python.exe" -m streamlit run app/revisar.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false --browser.serverAddress localhost
pause
