@echo off
setlocal
set "DEST=E:\NUIST3D"
set "BL=E:\blender\blender.exe"
if not exist "%BL%" goto missing
if not exist "E:\" goto missing
if not exist "%~dp0NUIST.blend" goto missing
if /I "%~dp0"=="%DEST%\" goto verify
cd /d "%~dp0" || goto fail
echo [1/4] Copying project to %DEST% without replacing existing files
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $src=(Get-Location).Path; $dst=$env:DEST; $files=@(Get-Item -LiteralPath 'NUIST.blend','README.md','README-v02.md','README-v03.md','Install_and_Open.cmd')+@(Get-ChildItem -LiteralPath 'scripts','data','references','renders','assets','v03','v04','pilot' -Recurse -File | Where-Object { $_.FullName -notmatch '\\(local|__pycache__)\\' -and $_.Name -ne 'candidate.blend' -and $_.Extension -ne '.blend1' }); foreach($f in $files){$path=Join-Path $dst $f.FullName.Substring($src.Length+1); if(Test-Path -LiteralPath $path){if((Get-FileHash -LiteralPath $path).Hash -ne (Get-FileHash -LiteralPath $f.FullName).Hash){throw ('Conflict: '+$path)}}}; foreach($f in $files){$path=Join-Path $dst $f.FullName.Substring($src.Length+1); [System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($path)) | Out-Null; if(-not (Test-Path -LiteralPath $path)){[System.IO.File]::Copy($f.FullName,$path,$false)}; if((Get-FileHash -LiteralPath $path).Hash -ne (Get-FileHash -LiteralPath $f.FullName).Hash){throw ('Copy failed: '+$path)}}"
if errorlevel 1 goto fail
:verify
cd /d "%DEST%" || goto fail
echo [2/4] Opening the saved scene in Blender and running checks
echo [3/4] Rendering eleven views with EEVEE into v04\renders\windows
"%BL%" -b "NUIST.blend" --python-exit-code 1 -P v04\verify.py -- windows
if errorlevel 1 goto fail
echo [4/4] Validation passed. Opening Blender.
start "" "%BL%" "%DEST%\NUIST.blend"
exit /b 0
:missing
echo Check E: drive, Blender path and extracted project files.
:fail
echo Stopped. Review the message above.
pause
exit /b 1
