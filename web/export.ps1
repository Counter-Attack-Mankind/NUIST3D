$ErrorActionPreference = "Stop"
$blender = if ($env:BLENDER) { $env:BLENDER } else { "E:/blender/blender.exe" }
& $blender -b "$PSScriptRoot/../NUIST.blend" --python-exit-code 1 -P "$PSScriptRoot/export.py"
exit $LASTEXITCODE
