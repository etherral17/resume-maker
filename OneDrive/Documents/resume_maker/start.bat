@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PYTHON=.venv\Scripts\python.exe"
) else (
    set "PYTHON=python"
)

echo Installing Python and Node dependencies...
%PYTHON% -m pip install -r requirements.txt
if errorlevel 1 goto :error
call npm install
if errorlevel 1 goto :error

start "Resume API" cmd /k "cd /d "%~dp0" && "%PYTHON%" -m uvicorn backend_api:app --host 127.0.0.1 --port 8000"
timeout /t 2 /nobreak >nul
start "Resume Frontend" cmd /k "cd /d "%~dp0" && npm run dev"

echo.
echo Resume Studio is starting.
echo Frontend: http://localhost:5173
start http://localhost:5173
exit /b 0

:error
echo Setup failed. Check the Python, pip, or npm output above.
exit /b 1
