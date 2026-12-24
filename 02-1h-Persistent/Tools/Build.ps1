$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$engine = $env:GODOT4
if (!$engine) { $engine = (Get-Command godot -ErrorAction Stop).Source }
if (-not (Test-Path -LiteralPath $engine)) { throw 'Set GODOT4 to the path of Godot 4.7.2 console executable.' }
$src = Join-Path $root 'Source'
$dest = Join-Path $root 'Build'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
& $engine --path $src --headless --import
if ($LASTEXITCODE -ne 0) { throw 'Asset import failed.' }
& $engine --path $src --headless --export-release 'Windows Desktop' (Join-Path $dest 'Otliv.exe')
if ($LASTEXITCODE -ne 0) { throw 'Windows export failed.' }
Copy-Item -LiteralPath (Join-Path $root 'README.md') -Destination $dest -Force
Get-ChildItem -LiteralPath $dest | Select-Object Name, Length
