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

if "%~1"=="" (
  echo ============================================================
  echo   THEM / SUA SAN PHAM TRONG BSVN BIM TOOLS
  echo   ^(Hoac mo http://127.0.0.1:8090/ neu thich bam tren web^)
  echo ============================================================
  set /p "MA=Nhap Ma san pham (VD: BSVN-GT, BSVN-SN, BSVN-THEP): "
  set /p "TEN=Nhap Ten san pham (bo trong neu giu ten cu): "
  set /p "GT=Nhap Gioi thieu (bo trong neu giu cu): "
  set /p "YT=Nhap Link YouTube (bo trong neu giu cu): "
  set /p "GIA=Nhap Gia ca (VD: 2.500.000d/nam hoac Lien he): "
  set /p "PUSH=Co tu dong day len GitHub luon khong? (y/n): "
  call :RUN_INTERACTIVE
  pause
  exit /b %ERRORLEVEL%
)

"%PY%" "%ROOT%tools\phan_mem_manager.py" --module %*
exit /b %ERRORLEVEL%

:RUN_INTERACTIVE
set "CMD_ARGS=--module --ma "%MA%""
if not "%TEN%"=="" set "CMD_ARGS=%CMD_ARGS% --ten "%TEN%""
if not "%GT%"=="" set "CMD_ARGS=%CMD_ARGS% --gioi-thieu "%GT%""
if not "%YT%"=="" set "CMD_ARGS=%CMD_ARGS% --youtube "%YT%""
if not "%GIA%"=="" set "CMD_ARGS=%CMD_ARGS% --gia "%GIA%""
if /I "%PUSH%"=="y" set "CMD_ARGS=%CMD_ARGS% --push"
"%PY%" "%ROOT%tools\phan_mem_manager.py" %CMD_ARGS%
exit /b %ERRORLEVEL%
