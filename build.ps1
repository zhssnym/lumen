# Builds dist\Lumen.exe (single-file, no console window) with PyInstaller.
# Usage:  .\build.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

python -m pip install --quiet --upgrade pyinstaller
if (Test-Path build) { Remove-Item -Recurse -Force build }
if (Test-Path dist)  { Remove-Item -Recurse -Force dist }

python -m PyInstaller --clean --noconfirm Lumen.spec

$exe = Join-Path $PSScriptRoot "dist\Lumen.exe"
if (-not (Test-Path $exe)) { throw "Build failed: $exe not found" }

$ver = (python -c "import src; print(src.__version__)").Trim()
$zip = Join-Path $PSScriptRoot "dist\Lumen-v$ver-windows-x64.zip"
Compress-Archive -Path $exe, (Join-Path $PSScriptRoot "README.md") -DestinationPath $zip -Force

"Built:"
Get-Item $exe, $zip | Format-Table Name, @{n="Size (MB)"; e={[math]::Round($_.Length / 1MB, 2)}} -AutoSize
