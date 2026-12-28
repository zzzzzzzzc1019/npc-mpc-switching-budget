param([int]$H=10000,[ValidateRange(1,12)][int]$Workers=6,[int]$Limit=400000,[int]$End=3999,[switch]$Prune,[switch]$Plain,[switch]$FirstOnly)
$ErrorActionPreference="Stop"
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
if(($Prune -and $Plain) -or ($FirstOnly -and ($Plain -or $Prune))){throw "Pick only one mode"}
$mode=if($Prune){2}elseif($Plain){0}elseif($FirstOnly){3}else{1}
Add-Type -Path (Join-Path $PSScriptRoot "Recheck.cs") -CompilerOptions '/optimize','/checked+'
[Recheck]::Run($PSScriptRoot,$H,$Workers,$Limit,$End,$mode)
