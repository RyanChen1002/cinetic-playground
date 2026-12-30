param(
    [string] $Output = "tests/out/Updraft-$(Get-Date -Format 'yyyyMMdd-HHmmss').mp4",
    [int] $Width = 1920,
    [int] $Fps = 60
)
$ErrorActionPreference = 'Stop'
$cache = Join-Path (Split-Path -Parent $PSScriptRoot) 'out'
$previousPath = $env:PATH
$previousPython = $env:PYTHONPATH
try {
    $env:PATH = "$cache/bin;$cache/node_modules/@ffprobe-installer/win32-x64;$env:PATH"
    if (Test-Path -LiteralPath "$cache/python/moderngl/__init__.py") {
        $env:PYTHONPATH = "$cache/python;$env:PYTHONPATH"
    }
    Get-Command ffmpeg,ffprobe,python -ErrorAction Stop | Out-Null
    python "$PSScriptRoot/make.py" $Output --width $Width --fps $Fps
    if ($LASTEXITCODE -ne 0) { throw 'The render did not complete.' }
    Get-Item -LiteralPath $Output
} finally {
    $env:PATH = $previousPath
    $env:PYTHONPATH = $previousPython
}
