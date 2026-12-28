param(
    [Parameter(Mandatory=$true)][string]$SourceFile,
    [Parameter(Mandatory=$true)][string]$Bound,
    [Parameter(Mandatory=$true)][int]$MaxLive,
    [Parameter(Mandatory=$true)][int]$EndStep,
    [Parameter(Mandatory=$true)][string]$LogFile
)
$ErrorActionPreference='Stop'
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
if(Test-Path -LiteralPath $LogFile){ throw 'Select a new log path' }
Add-Type -Path (Join-Path $PSScriptRoot 'ProjectedTail.cs') -CompilerOptions '/optimize+','/checked+'
[ProjectedTail]::Run($SourceFile,$Bound,$MaxLive,$EndStep,$LogFile)
