@echo off
rem Make member_kit.zip
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kit.ps1"
if "%1"=="" pause
