@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul

REM ============================================================
REM   BSVN - SUA & DANG WEBSITE (bimtechvn.com)
REM   Mot lenh duy nhat: xem/sua tai may  ->  day len web
REM   De file nay trong thu muc BSVN-WEBSITE roi bam dup.
REM   (Tu nhan thu muc cua chinh no nen o D: hay E: deu chay.)
REM ============================================================

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
cd /d "%ROOT%"
title BSVN - Sua ^& Dang Website

if not exist "%ROOT%\index.html" (
    echo [LOI] Khong thay index.html.
    echo Hay dat file nay NGAY TRONG thu muc BSVN-WEBSITE.
    echo Thu muc hien tai: %ROOT%
    pause
    exit /b 1
)

call :FIND_PY
call :FIND_GIT

:MENU
cls
echo ======================================================
echo    BSVN - SUA ^& DANG WEBSITE  (bimtechvn.com)
echo    Thu muc: %ROOT%
echo ======================================================
echo.
echo   [1] Mo website tai may de XEM ^& SUA  (localhost)
echo   [2] DUA LEN WEB  (day GitHub -^> cap nhat bimtechvn.com)
echo   [3] Mo de sua... xong hoi dua len
echo   [0] Thoat
echo.
set "CHON="
set /p "CHON=Chon (1/2/3/0): "
if "%CHON%"=="1" ( call :PREVIEW & goto MENU )
if "%CHON%"=="2" ( call :DEPLOY  & echo. & pause & goto MENU )
if "%CHON%"=="3" goto BOTH
if "%CHON%"=="0" exit /b 0
goto MENU

:BOTH
call :PREVIEW
echo.
echo Hay sua noi dung, luu file, F5 trinh duyet de xem lai.
echo.
set "OK="
set /p "OK=Da sua xong, dua len web luon chu? (c/k): "
if /I "%OK%"=="c" ( call :DEPLOY & echo. & pause )
goto MENU

REM ---------------- MO XEM / SUA ----------------
:PREVIEW
REM Mo trinh quan ly noi dung neu co (phan mem, doi tac, tin tuc, thu vien...)
if exist "%ROOT%\Them-Phan-Mem.bat" (
    echo Dang mo trinh quan ly noi dung...
    start "" "%ROOT%\Them-Phan-Mem.bat"
)
if defined PYEXE (
    REM Dung cong 5500; neu dang chay roi thi khong bat lai
    netstat -ano | findstr /R /C:":5500 .*LISTENING" >nul 2>&1
    if errorlevel 1 (
        echo Dang mo website tai http://localhost:5500 ...
        start "BSVN Website (localhost:5500)" cmd /k "cd /d ""%ROOT%"" ^& ""%PYEXE%"" -m http.server 5500"
        timeout /t 2 /nobreak >nul
    ) else (
        echo Website da chay san tai http://localhost:5500
    )
    start "" "http://localhost:5500/?admin=1"
) else (
    echo [!] Khong thay Python, mo truc tiep file (mot so tinh nang co the han che)...
    start "" "%ROOT%\index.html"
)
echo.
echo   * Che do quan tri da bat (localhost) - co the them/sua noi dung.
echo   * Sua xong nho LUU file va F5 trinh duyet.
exit /b 0

REM ---------------- DUA LEN WEB ----------------
:DEPLOY
if not defined GITEXE (
    echo [LOI] Chua cai Git. Tai tai: https://git-scm.com/
    exit /b 1
)
if not exist "%ROOT%\.git" (
    echo [LOI] Thu muc nay chua phai kho Git (khong thay .git).
    echo Khong the day len web tu day.
    exit /b 1
)

REM Sua loi "dubious ownership" khi doi o dia / OneDrive
set "RD=%ROOT:\=/%"
"%GITEXE%" config --global --add safe.directory "%RD%" >nul 2>&1

REM Xac dinh nhanh hien tai
set "BR=main"
for /f "delims=" %%b in ('"%GITEXE%" -C "%ROOT%" rev-parse --abbrev-ref HEAD 2^>nul') do set "BR=%%b"

echo.
echo === Dang kiem tra thay doi (nhanh: %BR%) ===
"%GITEXE%" -C "%ROOT%" add -A

set "HASCHANGE="
for /f "delims=" %%s in ('"%GITEXE%" -C "%ROOT%" status --porcelain') do set "HASCHANGE=1"

if defined HASCHANGE (
    set "STAMP=%date% %time%"
    "%GITEXE%" -C "%ROOT%" commit -m "Cap nhat website (!STAMP!)" >nul
    echo - Da luu ban sua (commit).
) else (
    echo - Khong co thay doi moi tren may.
)

echo === Dong bo voi GitHub ===
"%GITEXE%" -C "%ROOT%" pull --rebase origin %BR%
if errorlevel 1 (
    echo [!] Co xung dot khi dong bo. Dang huy rebase de an toan...
    "%GITEXE%" -C "%ROOT%" rebase --abort >nul 2>&1
    echo Hay mo GitHub Desktop de xu ly xung dot, roi chay lai.
    exit /b 1
)

echo === Day len web ===
"%GITEXE%" -C "%ROOT%" push origin %BR%
if errorlevel 1 (
    echo [LOI] Day that bai. Kiem tra dang nhap GitHub (GitHub Desktop / Credential Manager).
    exit /b 1
)

echo.
echo === DA DAY LEN THANH CONG ===
echo Web se cap nhat sau ~1-2 phut tai: https://bimtechvn.com/
echo (Mo web nho bam Ctrl+F5 de tai lai ban moi.)
exit /b 0

REM ================= SUBROUTINES =================
:FIND_PY
set "PYEXE="
for /f "delims=" %%P in ('py -3 -c "import sys;print(sys.executable)" 2^>nul') do if not defined PYEXE set "PYEXE=%%P"
if defined PYEXE exit /b 0
for %%P in (python.exe) do (
    for /f "delims=" %%Q in ('where %%P 2^>nul') do (
        echo %%Q | findstr /I "WindowsApps" >nul 2>&1
        if errorlevel 1 if not defined PYEXE set "PYEXE=%%Q"
    )
)
exit /b 0

:FIND_GIT
set "GITEXE="
for /f "delims=" %%G in ('where git 2^>nul') do if not defined GITEXE set "GITEXE=%%G"
if defined GITEXE exit /b 0
for %%G in (
    "C:\Program Files\Git\cmd\git.exe"
    "C:\Program Files\Git\bin\git.exe"
    "C:\Program Files (x86)\Git\cmd\git.exe"
) do if not defined GITEXE if exist "%%~G" set "GITEXE=%%~G"
exit /b 0
