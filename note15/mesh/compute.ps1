param([string]$Dir,[int]$V,[long]$Q,[int]$Stride)
$ErrorActionPreference='Stop'
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Add-Type -Path (Join-Path $PSScriptRoot 'GridChecked.cs') -CompilerOptions '/checked+','/optimize+'
[GridChecked]::Run($Dir,$V,$Q,$Stride)
