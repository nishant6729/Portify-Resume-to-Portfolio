@echo off
setlocal EnableExtensions
title Portify - One-click starter
cd /d "%~dp0"

echo ============================================
echo   Portify - Resume to Portfolio
echo   One-click Windows starter
echo ============================================
echo.

rem ---------- Check Python ----------
set "PY_CMD="
py -3 --version >nul 2>&1
if not errorlevel 1 set "PY_CMD=py -3"
if not defined PY_CMD (
    python --version >nul 2>&1
    if not errorlevel 1 set "PY_CMD=python"
)
if not defined PY_CMD (
    echo [1/4] Python nahi mila. winget se Python 3.12 install kar raha hoon...
    winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    echo.
    echo Python install ho gaya hoga. Is window ko BAND karo aur
    echo START_PORTIFY.bat ko dobara double-click karo.
    echo Agar winget fail hua ho to python.org se Python install karke
    echo "Add python.exe to PATH" tick karna, phir dobara chalana.
    pause
    exit /b 1
)
echo [1/4] Python mil gaya:
%PY_CMD% --version

rem ---------- Check Node / npm ----------
where npm >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: npm nahi mila. nodejs.org se Node.js LTS install karo,
    echo phir START_PORTIFY.bat dobara chalao.
    pause
    exit /b 1
)
echo [2/4] Node/npm mil gaya.

rem ---------- Backend setup ----------
echo [3/4] Backend setup kar raha hoon...
if not exist "backend\.venv\Scripts\python.exe" (
    %PY_CMD% -m venv "backend\.venv"
    if errorlevel 1 (
        echo ERROR: virtual environment nahi ban paya.
        pause
        exit /b 1
    )
)
"backend\.venv\Scripts\python.exe" -m pip install --upgrade pip >nul
"backend\.venv\Scripts\python.exe" -m pip install -r "backend\requirements.txt"
if errorlevel 1 (
    echo ERROR: backend packages install nahi hue. Internet check karke dobara chalao.
    pause
    exit /b 1
)

rem ---------- Frontend setup ----------
echo [4/4] Frontend setup kar raha hoon...
if not exist "frontend\node_modules" (
    pushd frontend
    call npm install
    if errorlevel 1 (
        popd
        echo ERROR: npm install fail hua. Internet check karke dobara chalao.
        pause
        exit /b 1
    )
    popd
) else (
    echo Frontend packages pehle se installed hain.
)

echo.
echo Backend aur frontend alag windows me start kar raha hoon...
start "Portify Backend - http://127.0.0.1:8000" /d "%~dp0backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"
start "Portify Frontend - http://localhost:5173" /d "%~dp0frontend" cmd /k "npm run dev"

echo Browser khul raha hai: http://localhost:5173
timeout /t 6 /nobreak >nul
start "" "http://localhost:5173"

echo.
echo Ho gaya. Dono server windows khuli rehne do.
echo Band karne ke liye dono windows me Ctrl+C dabao ya windows band kar do.
echo Sample resume: sample-resume\Alex_Sharma_Sample_Resume.pdf
pause
endlocal
