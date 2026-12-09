@echo off
chcp 65001 >nul
setlocal
set "ROOT=%~dp0"
set "PY="

where python >nul 2>&1 && set "PY=python"
if not defined PY if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
if not defined PY if exist "%ROOT%..\BSVN-BIMGIS\backend\.venv\Scripts\python.exe" set "PY=%ROOT%..\BSVN-BIMGIS\backend\.venv\Scripts\python.exe"

if not defined PY (
  echo [LOI] Khong tim thay Python tren may!
  pause
  exit /b 1
)

echo Dang mo cong cu Quan ly Tab Phan mem (http://127.0.0.1:8090)...
start "" "http://127.0.0.1:8090/"
"%PY%" "%ROOT%tools\phan_mem_manager.py"
pause
