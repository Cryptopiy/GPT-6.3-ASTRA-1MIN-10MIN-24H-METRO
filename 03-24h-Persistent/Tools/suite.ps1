# Run the standalone Windows build against the game's test drivers.
param(
    [string] $Tag = "manual",
    [string] $Pack = "Build",
    [string] $Cases = "",
    [string] $Video = "story",
    [string] $Size = "1280x720",
    [ValidateRange(1,6)] [int] $Workers = 4,
    [ValidateRange(80,600)] [int] $Timeout = 360
)
$ErrorActionPreference = 'Stop'
if ($Tag -notmatch '^[a-zA-Z0-9_-]+$') { throw "Invalid QA folder name" }
if ($Size -notmatch '^\d+x\d+$') { throw "Invalid resolution" }
if ($Pack -notmatch '^(Build|Stable[\\/][a-zA-Z0-9_-]+)$') { throw "Use Build or a Stable copy" }
$project = Split-Path -Parent $PSScriptRoot
$folder = Join-Path $project $Pack
$launch = Join-Path $folder 'Zaton.exe'
if (!(Test-Path -LiteralPath $launch)) { throw "No exported executable in $folder" }
$out = Join-Path (Join-Path $project 'QA') $Tag
$logs = Join-Path $out 'logs'
[void][System.IO.Directory]::CreateDirectory($logs)
if (!$Cases) {
    $Cases = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'windows.tests') -Raw -Encoding UTF8
}
$selection = @($Cases -split '[,\s]+' | Where-Object { $_ } | Select-Object -Unique)
$display = @($Video -split '[,\s]+' | Where-Object { $_ })
if ($selection.Count -eq 0) { throw "Specify test cases" }
foreach ($key in $selection) {
    if ($key -notmatch '^[a-z0-9_]+$') { throw "Unknown form of test name" }
}
$start = [DateTime]::UtcNow
$problems = [System.Collections.Generic.List[string]]::new()
$jobs = [System.Collections.ArrayList]::new()
$info = [System.Collections.Generic.List[object]]::new()
$cursor = 0
$highest = 0
while ($jobs.Count -gt 0 -or $cursor -lt $selection.Count) {
    while ($jobs.Count -lt $Workers -and $cursor -lt $selection.Count) {
        $key = $selection[$cursor++]
        $path = Join-Path $logs ($key + '.log')
        $gui = $display -contains $key
        $options = '--headless'
        if ($gui) { $options = '--windowed --resolution ' + $Size + ' --position 5,5 --audio-driver Dummy' }
        $options += ' --fixed-fps 60 --quit-after 16000 --log-file "' + $path + '" -- --qa --run=' + $key
        if ($gui) {
            $pictures = if ($key -eq 'story') { $out } else { Join-Path $out $key }
            $options += ' --out="' + $pictures + '"'
        }
        $created = [DateTime]::UtcNow
        $proc = Start-Process -FilePath $launch -WorkingDirectory $folder -ArgumentList $options -WindowStyle Hidden -PassThru
        [void] $jobs.Add([pscustomobject]@{ Handle=$proc; Test=$key; File=$path; Born=$created; Graphics=$gui })
        $highest = [Math]::Max($highest, $jobs.Count)
    }
    if ($jobs.Count -gt 0) { [void]$jobs[0].Handle.WaitForExit(480) }
    foreach ($job in $jobs.ToArray()) {
        $duration = ([DateTime]::UtcNow - $job.Born).TotalSeconds
        $proc = $job.Handle
        if (!$proc.HasExited) {
            if ($duration -le $Timeout) { continue }
            Write-Output ("TIMEOUT " + $job.Test + " PID " + $proc.Id)
            $proc.Kill()
            $proc.WaitForExit()
        }
        $exitCode = $proc.ExitCode
        $proc.Dispose()
        $jobs.Remove($job)
        $raw = ''
        if (Test-Path -LiteralPath $job.File) { $raw = [System.IO.File]::ReadAllText($job.File) }
        $passed = $exitCode -eq 0 -and $raw.Contains('RESULT PASS') -and !$raw.Contains('ERROR') -and !$raw.Contains('RESULT FAIL')
        if (!$passed) {
            $problems.Add($job.Test)
            Write-Output ('FAIL ' + $job.Test)
            $raw -split '\r?\n' | Select-Object -Last 9
        }
        $info.Add([pscustomobject]@{
            Case=$job.Test; Rendered=$job.Graphics; Pass=$passed; Seconds=[Math]::Round($duration,3)
            Exit=$exitCode; StartUTC=$job.Born.ToString('o')
        })
        if ($info.Count % 10 -eq 0) { Write-Output ('Finished {0}/{1}' -f $info.Count, $selection.Count) }
    }
}
$info | Export-Csv -LiteralPath (Join-Path $logs 'summary.csv') -Encoding UTF8
$cost = [Math]::Round(([DateTime]::UtcNow - $start).TotalSeconds,1)
Write-Output ("WINDOWS {0}/{1} passed in {2}s with {3} instances max." -f ($selection.Count-$problems.Count),$selection.Count,$cost,$highest)
if ($problems.Count) { throw ("Errors in " + ($problems -join ', ')) }
