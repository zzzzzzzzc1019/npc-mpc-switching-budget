param(
    [Parameter(Mandatory=$true)][string]$Work,
    [Parameter(Mandatory=$true)][int]$First,
    [Parameter(Mandatory=$true)][int]$Last
)
$ErrorActionPreference='Stop'
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Add-Type -Path (Join-Path $PSScriptRoot 'QTube.cs') -CompilerOptions '/checked+','/optimize+'
[QTube]::Run((Join-Path $Work 'source.txt'), (Join-Path $Work 'target.txt'),
                 (Join-Path $Work 'rows.csv'), 1050000, $First, $Last, 1, "5121438883741", 1000000)
