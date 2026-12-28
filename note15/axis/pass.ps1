param(
    [Parameter(Mandatory=$true)][string]$Work,
    [Parameter(Mandatory=$true)][int]$E4,
    [Parameter(Mandatory=$true)][long]$Cap,
    [Parameter(Mandatory=$true)][ValidateSet(0,1)][int]$Inverse
)
$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'AxisSweep.cs') -CompilerOptions '/checked+','/optimize+'
[AxisSweep]::Run((Join-Path $Work 'source.txt'), (Join-Path $Work 'spans.csv'),
                 (Join-Path $Work 'rows.csv'), $E4, $Cap, [bool]$Inverse)
