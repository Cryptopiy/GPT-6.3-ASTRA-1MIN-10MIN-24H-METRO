param([switch]$SkipImport,[string]$Target='Build',[string]$GodotPath='')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
if(!$GodotPath) {
    if(Test-Path -LiteralPath 'RUN.json'){
        $GodotPath=(Get-Content 'RUN.json' -Raw -Encoding UTF8|ConvertFrom-Json).godot
    } else {
        $GodotPath=(Get-Command -Name 'godot' -CommandType Application -ErrorAction Stop).Source
    }
}
[void][System.IO.Directory]::CreateDirectory((Join-Path $root 'QA'))
$src=Join-Path $root 'Source'
$bin=Join-Path $root $Target
[System.IO.Directory]::CreateDirectory($bin)|Out-Null
if(!$SkipImport){
    & $GodotPath --headless --path $src --import --log-file "$root\QA\import.log" *> "$root\QA\import.txt"
    if($LASTEXITCODE -ne 0){Get-Content 'QA/import.txt' -Tail 35; throw 'Import failed.'}
}
& $GodotPath --headless --path $src --export-release "Windows Desktop" "$bin\Zaton.exe" --log-file "$root\QA\export.log" *> "$root\QA\export.txt"
if($LASTEXITCODE -ne 0){Get-Content 'QA/export.txt' -Tail 35; throw 'Export failed.'}
& $GodotPath --headless --path $src --script "$root\Tools\notices.gd" -- "$bin"
if($LASTEXITCODE -ne 0){throw 'Godot component list unavailable.'}
Get-ChildItem -LiteralPath $bin | Format-Table Name,Length,LastWriteTimeUtc
$reports=@('QA/export.log')
if(!$SkipImport){$reports+='QA/import.log'}
Select-String -LiteralPath $reports -Pattern 'ERROR|WARNING' | Select-Object -First 30
