param(
    [Parameter(Mandatory=$true)][string]$Work,
    [Parameter(Mandatory=$true)][int]$E4,
    [Parameter(Mandatory=$true)][long]$Cap,
    [Parameter(Mandatory=$true)][string]$Limit
)
$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'QAxisSweep.cs') -CompilerOptions '/checked+','/optimize+'
[QAxisSweep]::Run((Join-Path $Work 'source.txt'), (Join-Path $Work 'spans.csv'),
                  (Join-Path $Work 'rows.csv'), $E4, $Limit, $Cap)
