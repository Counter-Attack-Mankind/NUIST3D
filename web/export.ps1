$ErrorActionPreference = "Stop"
$blender = if ($env:BLENDER) { $env:BLENDER } else { "E:/blender/blender.exe" }
$source = if ($env:NUIST_BLEND) { $env:NUIST_BLEND } else { "$PSScriptRoot/../NUIST.blend" }
& $blender -b $source --python-exit-code 1 -P "$PSScriptRoot/export.py"
exit $LASTEXITCODE
