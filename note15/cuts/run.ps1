param([string]$Work,[int]$Q,[int]$First,[int]$Last,[string]$Cost)
$ErrorActionPreference='Stop'
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Add-Type -Path (Join-Path $PSScriptRoot '../tube/TubeCheck.cs') -CompilerOptions '/checked+','/optimize+'
[TubeCheck]::Run((Join-Path $Work 'source.txt'),(Join-Path $Work 'target.txt'),(Join-Path $Work 'result.csv'),$Q,$First,$Last,1,$Cost,1000000)
