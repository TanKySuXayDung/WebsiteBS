@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".github\workflows" mkdir ".github\workflows"
copy /Y "tools\deploy-pages.yml" ".github\workflows\deploy-pages.yml" >nul
if errorlevel 1 (
  echo [LOI] Khong chep duoc workflow.
  pause
  exit /b 1
)
echo [OK] Da cap nhat .github\workflows\deploy-pages.yml
echo Tiep theo: chay Day-Website-Len-GitHub.bat de day len GitHub.
pause
