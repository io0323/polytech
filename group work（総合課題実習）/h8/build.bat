@echo off
rem Build for H8/36064 with H8 gcc
rem   build.bat            -> src
rem   build.bat exercise   -> exercise
rem Change CROSS if the gcc name is different (example: h8300-hms-).
setlocal
cd /d "%~dp0"
if "%CROSS%"=="" set CROSS=h8300-elf-
%CROSS%gcc --version >nul 2>nul
if errorlevel 1 goto nogcc
set LIBS=-lgcc
if "%CROSS%"=="h8300-hms-" set LIBS=
set FROM=%1
if "%FROM%"=="" set FROM=src
set S=..\%FROM%
set OUT=morse_%FROM%
%CROSS%gcc -mh -mn -O1 -std=gnu89 -ffreestanding -Wall -I../include -nostdlib -T h8_36064.ld -o %OUT%.elf %S%\pin.c %S%\output.c %S%\button.c %S%\song.c %S%\player.c %S%\app.c %S%\lamp.c %S%\stage.c %S%\member1.c %S%\member2.c %S%\member3.c %S%\member4.c %S%\member5.c %S%\member6.c %S%\main.c startup.S %LIBS%
if errorlevel 1 goto failed
%CROSS%objcopy -O srec %OUT%.elf %OUT%.mot
%CROSS%objcopy -O binary %OUT%.elf %OUT%.bin
echo OK: %OUT%.mot %OUT%.bin
goto end
:nogcc
echo NG: %CROSS%gcc was not found. Add its folder to PATH, or change CROSS.
goto end
:failed
echo NG: build failed
:end
pause
