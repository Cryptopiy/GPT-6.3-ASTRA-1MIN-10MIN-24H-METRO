[CmdletBinding()]
param([switch]$Render,[switch]$Benchmark)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$exe = Join-Path $root 'Build\Otliv.exe'
$reports = Join-Path $root ('Tests\run-' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))
if (!(Test-Path -LiteralPath $exe)) { throw "Missing $exe" }
function Invoke-OtlivCheck {
    param([string]$Label,[string[]]$EngineArgs,[string[]]$GameArgs,[string[]]$Required)
    $out = Join-Path $reports $Label
    New-Item -ItemType Directory -Force -Path $out | Out-Null
    $log = Join-Path $out 'report.log'
    Write-Output "Running $Label"
    & $exe --disable-vsync --quit-after 95000 @EngineArgs --log-file $log -- @GameArgs "out=$out" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "$Label exited with code $LASTEXITCODE" }
    $data = Get-Content -LiteralPath $log -Raw -Encoding UTF8
    if ($data -match 'ERROR|FAILED|QA FAIL') { throw "Failed. See $log" }
    foreach ($item in $Required) {
        if (!$data.Contains($item)) { throw "Missing $item in $log" }
    }
    Write-Output "Passed $Label. See $log"
}
$route = @('STATE dead','STATE won','QA FINISH kills 5','loads [1, 1, 1]','VICTORY REPLAY OK')
$display = @('--windowed','--resolution','1920x1080')
$fixed = @('--fixed-fps','60')
Invoke-OtlivCheck 'headless' (@('--headless') + $fixed) @('--qa','--replay') $route
if ($Render) {
    Invoke-OtlivCheck 'controls' ($display + $fixed) @('--keys') @('CONTROL TEST END []','CONTROL BRIDGE OK','CONTROL WATER OK')
    Invoke-OtlivCheck 'route' ($display + $fixed) @('--qa','--replay') $route
}
if ($Benchmark) {
    Invoke-OtlivCheck 'benchmark' $display @('--benchmark','--qa','--live') @('BENCH whole','BENCH GPU','QA FINISH kills 5')
}
