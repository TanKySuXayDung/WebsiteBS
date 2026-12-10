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

rem --- Sua loi "dubious ownership" (thuong gap khi doi o dia D -> E) ---
set "RD=%ROOT:~0,-1%"
set "RD=%RD:\=/%"
git config --global --add safe.directory "%RD%" >nul 2>&1

echo ==================================================
echo   DANG TU DONG LUU VA DAY WEBSITE LEN GITHUB...
echo ==================================================
"%PY%" "%ROOT%tools\phan_mem_manager.py" --push
if errorlevel 1 (
  echo.
  echo [LOI] Day len GitHub chua thanh cong. Vui long xem thong bao o tren.
  pause
  exit /b 1
)
echo.
echo [HOAN TAT] Da day website len GitHub (WebsiteBS). Cho ~1 phut de bimtechvn.com cap nhat!
pause
