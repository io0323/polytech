@echo off
rem Build for H8/36064 with H8 gcc
rem   build.bat            -> src
rem   build.bat exercise   -> exercise
rem Change CROSS if the gcc name is different.
setlocal
cd /d %~dp0
set CROSS=h8300-elf-
set LIBS=-lgcc
if "%CROSS%"=="h8300-hms-" set LIBS=
set FROM=%1
if "%FROM%"=="" set FROM=src
set S=..\%FROM%
set OUT=morse_%FROM%
%CROSS%gcc -mh -mn -O1 -std=gnu89 -ffreestanding -Wall -I../include -nostdlib -T h8_36064.ld -o %OUT%.elf %S%\pin.c %S%\output.c %S%\button.c %S%\song.c %S%\player.c %S%\app.c %S%\lamp.c %S%\main.c startup.S %LIBS%
if errorlevel 1 goto failed
%CROSS%objcopy -O srec %OUT%.elf %OUT%.mot
%CROSS%objcopy -O binary %OUT%.elf %OUT%.bin
echo OK: %OUT%.mot %OUT%.bin
goto end
:failed
echo NG: build failed
:end
pause
