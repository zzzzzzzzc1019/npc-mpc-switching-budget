param(
    [Parameter(Mandatory=$true)][string]$Work,
    [Parameter(Mandatory=$true)][int]$First,
    [Parameter(Mandatory=$true)][int]$Last
)
$ErrorActionPreference='Stop'
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Add-Type -Path (Join-Path $PSScriptRoot 'TubeCheck.cs') -CompilerOptions '/checked+','/optimize+'
[TubeCheck]::Run((Join-Path $Work 'source.txt'), (Join-Path $Work 'target.txt'),
                 (Join-Path $Work 'rows.csv'), 7423, $First, $Last, 1, "5131853413636", 1000000)
