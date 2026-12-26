@echo off
rem Test one function with Visual Studio 2022
rem   one.bat B4
rem   one.bat        (asks the number)
setlocal
if defined VSCMD_VER goto run
pushd "%ProgramFiles(x86)%\Microsoft Visual Studio\Installer" 2>nul
if errorlevel 1 goto novs
set "VSDIR="
for /f "delims=" %%i in ('vswhere.exe -latest -products * -property installationPath') do set "VSDIR=%%i"
popd
if not exist "%VSDIR%\VC\Auxiliary\Build\vcvars64.bat" goto novs
call "%VSDIR%\VC\Auxiliary\Build\vcvars64.bat" >nul
:run
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0one.ps1" %1
exit /b %errorlevel%
:novs
echo Visual Studio 2022 (C++) was not found.
pause
exit /b 2
