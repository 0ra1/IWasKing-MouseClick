param(
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ReleaseDir = Join-Path $ProjectRoot "release"
$WorkDir = Join-Path $ProjectRoot "build\work"
$Icon = Join-Path $ProjectRoot "assets\iwasking.ico"
$PackageIcon = Join-Path $ProjectRoot "src\iwasking_mouseclick\assets\iwasking.ico"
$VersionFile = Join-Path $ProjectRoot "build\version_info.txt"

& $Python -m pip install -e "$ProjectRoot[dev]"
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
& $Python (Join-Path $ProjectRoot "tools\generate_icon.py")
if ($LASTEXITCODE -ne 0) { throw "Icon generation failed." }
& $Python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests failed." }
& $Python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name "IWasKing_MouseClick" `
    --icon $Icon `
    --version-file $VersionFile `
    --paths (Join-Path $ProjectRoot "src") `
    --add-data "$PackageIcon;iwasking_mouseclick\assets" `
    --distpath $ReleaseDir `
    --workpath $WorkDir `
    --specpath (Join-Path $ProjectRoot "build") `
    (Join-Path $ProjectRoot "launcher.py")
if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed." }

Write-Host "Built: $(Join-Path $ReleaseDir 'IWasKing_MouseClick.exe')"
