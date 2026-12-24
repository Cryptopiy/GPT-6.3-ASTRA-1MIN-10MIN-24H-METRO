# Offline only. Regenerate the district panoramas after moving a vehicle,
# lamp or building. Use -Install to replace the ten source assets.
param([switch]$Install)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$cfg=@{godot=$env:GODOT4}
$src=Join-Path $root 'Source'
$stamp=[DateTime]::UtcNow.ToString("yyyyMMdd-HHmmss")
$out=Join-Path $root ("QA\Survey-"+$stamp)
[void][System.IO.Directory]::CreateDirectory($out)
& $cfg.godot --path $src --script "$PSScriptRoot\observer.gd" --windowed --resolution 864x486 --fixed-fps 60 --quit-after 15000 --audio-driver Dummy --log-file "$out\capture.log" -- --qa --run=pack --survey-only "--out=$out"
if($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath "$out\survey.json")){throw 'Capture failed'}
if(Select-String -LiteralPath "$out\capture.log" -Pattern 'ERROR|RESULT FAIL' -Quiet){throw 'Capture failed'}
& $cfg.godot --headless --path $src --script "$PSScriptRoot\polar.gd" -- $out
if($LASTEXITCODE -ne 0){throw 'Projection failed'}
$maps=@(Get-ChildItem -LiteralPath $out -Filter 'angle??.webp' -File)
if($maps.Count -ne 10){throw 'Expected ten viewpoints'}
if($Install){
    foreach($map in $maps){
        Copy-Item -LiteralPath $map.FullName -Destination "$src\materials" -Force
    }
    & $cfg.godot --headless --path $src --import
    if($LASTEXITCODE -ne 0){throw 'Import failed'}
}
Write-Output $out
