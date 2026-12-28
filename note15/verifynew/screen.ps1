param([int]$V6,[int]$Q)
$ErrorActionPreference='Stop'
$target=Join-Path $PSScriptRoot ('v'+$V6+'_q'+$Q)
Add-Type -Path (Join-Path $PSScriptRoot '../confirm/PairSweep.cs') -CompilerOptions '/checked+','/optimize+'
[PairSweep]::RunCandidate($target,$V6,$Q)
