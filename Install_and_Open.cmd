@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist NUIST.blend exit /b 2
if not defined BLENDER set "BLENDER=E:\blender\blender.exe"
if not exist "%BLENDER%" set "BLENDER=blender"
start "" "%BLENDER%" "%~dp0NUIST.blend"
