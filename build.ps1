# Builds the Lumen release artifacts into dist\:
#   Lumen.exe                        portable single-file app (PyInstaller)
#   Lumen-v<ver>-windows-x64.zip     the portable exe plus README
#   Lumen-Setup-v<ver>.exe           installer (Inno Setup, skipped if ISCC.exe is not installed)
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

$outputs = @($exe, $zip)

# Installer: use Inno Setup if it is installed (winget install JRSoftware.InnoSetup).
$iscc = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($iscc) {
    & $iscc /Q "/DAppVersion=$ver" (Join-Path $PSScriptRoot "installer.iss")
    if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed with exit code $LASTEXITCODE" }
    $setup = Join-Path $PSScriptRoot "dist\Lumen-Setup-v$ver.exe"
    if (-not (Test-Path $setup)) { throw "Installer build failed: $setup not found" }
    $outputs += $setup
} else {
    Write-Warning "Inno Setup not found, skipping installer. Install it with: winget install JRSoftware.InnoSetup"
}

"Built:"
Get-Item $outputs | Format-Table Name, @{n="Size (MB)"; e={[math]::Round($_.Length / 1MB, 2)}} -AutoSize
